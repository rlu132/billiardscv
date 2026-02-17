import sys
import numpy as np
import cv2
import os

# Define output window size
ouput_points = np.float32([ [0,0], [0,960], [1500,0], [1500,960]])

import cv2
import numpy as np

def detect_circles_by_contours(image, min_area=100, max_area=10000, circularity_thresh=0.7):
    _, thresh = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)
    
    # Find contours
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    circles = []
    output = image.copy()
    
    for contour in contours:
        # Calculate area
        area = cv2.contourArea(contour)
        
        # Filter by area
        if area < min_area or area > max_area:
            continue
        
        # Calculate perimeter
        perimeter = cv2.arcLength(contour, True)
        
        if perimeter == 0:
            continue
        
        # Calculate circularity: 4(area/perimeter�)
        # Perfect circle = 1.0
        circularity = 4 * np.pi * area / (perimeter ** 2)
        
        # Filter by circularity
        if circularity >= circularity_thresh:
            # Get enclosing circle
            (x, y), radius = cv2.minEnclosingCircle(contour)
            center = (int(x), int(y))
            radius = int(radius)
            
            circles.append({
                'center': center,
                'radius': radius,
                'circularity': circularity,
                'area': area
            })
            
            # Draw
            cv2.circle(output, center, radius, (0, 255, 0), 2)
            cv2.circle(output, center, 2, (0, 0, 255), 3)
            cv2.putText(output, f"{circularity:.2f}", 
                       (center[0]-20, center[1]-radius-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
    
    return circles, output


def detect(frame):
	# Preprocessing Frame
	frame_p = cv2.GaussianBlur(frame,(5,5),0)
	frame_p = cv2.cvtColor(frame_p, cv2.COLOR_RGB2BGR)
	hsv = cv2.cvtColor(frame_p, cv2.COLOR_RGB2HSV)
	gray = cv2.cvtColor(frame_p, cv2.COLOR_RGB2GRAY)
	b,g,r = cv2.split(frame_p)
	h,s,v = cv2.split(hsv)
	
	# Finding edges/circles
	edges = cv2.Canny(g, 100, 300, apertureSize=5)
	circles = cv2.HoughCircles(edges,cv2.HOUGH_GRADIENT,1, 30,param1=110,
							param2=17,minRadius=15,maxRadius=25)
	
	circles, output = detect_circles_by_contours(gray, circularity_thresh=0.75)


	# Marking circles
	if circles is not None:
		circles = np.uint16(np.around(circles))
		for i in circles[0,:-1]:
			cv2.circle(frame,(i[0],i[1]),i[2],(0,255,0),3)
	
	return output


if __name__ == "__main__":
	points_path = "perspective_coords.npy"
	if os.path.exists(points_path):
		points = np.load(points_path).astype(np.float32)
		
	else:
		print("No saved points found")