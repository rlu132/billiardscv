import setup
import detection
import numpy as np
import cv2
import os

# Define output window size
ouput_points = np.float32([ [0,0], [0,960], [1500,0], [1500,960]])

def session_start():
	print("starting session")
	if os.path.exists("session_num.npy"):
		return np.load("session_num.npy").astype(np.int16)
	return 0

def session_end(snum):
	if snum is not None:
		print("session ended")
		np.save("session_num.npy", snum+1)

def main():
	snum = session_start()
	fnum = 1
	cali = input("Calibrate?")
	if cali == 'y':
		perspective_points = setup.calibrate()
	else:
		points_path = "perspective_coords.npy"
		if os.path.exists(points_path):
			perspective_points = np.load(points_path).astype(np.float32)

	vs = cv2.VideoCapture(1)

	while True:
		ret, frame = vs.read()
		
		if ret and frame is not None:
			M = cv2.getPerspectiveTransform(perspective_points, ouput_points)
			frame = cv2.warpPerspective(frame, M, (1500,960))
		
			#frame = detection.detect(frame)

			cv2.imshow('frame', frame)
		
		if cv2.waitKey(1) & 0xFF == ord('s'):
			save_path = "./images/s" + str(snum) + "f" + str(fnum) + ".jpeg"
			print("saving frame to ", save_path)
			cv2.imwrite(save_path, frame)
			fnum += 1
		elif cv2.waitKey(1) & 0xFF == ord('q'):
			print("quitting...")
			cv2.destroyAllWindows()
			break
	session_end(snum)

if __name__ == "__main__":
	main()