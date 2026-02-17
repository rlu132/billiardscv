import sys
import numpy as np
import cv2
import os


# Define output window size
ouput_points = np.float32([ [0,0], [0,960], [1500,0], [1500,960]])


def load():
	points_path = "perspective_coords.npy"
	if os.path.exists(points_path):
		points = np.load(points_path).astype(np.float32)
		
		
		vs = cv2.VideoCapture(1)
		while True:
			ret, frame = vs.read()

			#ouput_points = np.float32([ [0,0], [0,960], [1500,0], [1500,960]])
			M = cv2.getPerspectiveTransform(points, ouput_points)
			result = cv2.warpPerspective(frame, M, (1500,960))
			cv2.imshow('preview', result)
			
			if cv2.waitKey(1) & 0xFF == ord('q'):
				cv2.destroyAllWindows()
				break
		
		vs.release()

		c = input("Use existing coords?")
		if c == 'y':
			return points
	return None

def calibrate():
	preview = load()
	if preview is not None:
		return preview

	vs = cv2.VideoCapture(1)
	#input("Press Enter to begin calibration")
	calibration_frame = None
	while True:
		ret, frame = vs.read()

		if ret and frame is not None:
			# prep frame for operations by blurring the image, then converting to BGR and splitting channels
			frame = cv2.GaussianBlur(frame,(5,5),0)

			bgr = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
			hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
			b,g,r = cv2.split(bgr)
			h,s,v = cv2.split(hsv)
		
			# detect edges using the blue channel only
			edges = cv2.Canny(r, 50000, 70000, apertureSize=7, L2gradient=True)
		
			# find contours given canny img, then sort them by their area
			# contourArea(x,True) can give duplicate values so we take the negative values, meaning the contour is oriented counterclockwise, which means it is the inner part of the countour.
			contours, hierarchy = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_NONE)
			contours = sorted(contours, key=lambda x: cv2.contourArea(x,True))[0:4]

			# calculate centers of the contours using centroid, then draw contour along with center
			points = []
			for i in contours:
				M = cv2.moments(i)
				if M['m00'] != 0 and M['m00'] != 0:
					cX = int(M['m10']/M['m00'])
					cY = int(M['m01']/M['m00'])
					cv2.drawContours(frame, i, -1,(0,255,0),3)
					cv2.circle(frame, (cX,cY), 7, (0,0,255), -1)
					points.append([cX,cY])
			points = np.float32(points)
			idx = np.argsort(points.sum(axis=1))
			ordered = points[idx] 
			

			# create target points for perspective transformation, calculate the transform matrix then transform
			#ouput_points = np.float32([ [0,0], [0,960], [1500,0], [1500,960]])
			M = cv2.getPerspectiveTransform(ordered, ouput_points)
			result = cv2.warpPerspective(frame, M, (1500,960))

		cv2.imshow('frame', frame)
		if cv2.waitKey(1) & 0xFF == ord('q'):
			cv2.destroyAllWindows()
			sav = input("Save configuration? (y/n)")
			if sav == 'y':
				np.save("perspective_coords.npy", ordered)
			return ordered

if __name__ == "__main__":
	points = calibrate()
	print("Using: ", points)