import sys
import cv2 as cv
import numpy as np
 
def save_images(circles):
   circles = [circles[i][:,:,:3] for i in range(len(circles))]
   np.save('image_set', circles)

def main(argv):
    default_file = 'IMG_4433.jpg'
    filename = argv[0] if len(argv) > 0 else default_file

    # Loads an image
    img = cv.imread(cv.samples.findFile(filename), cv.IMREAD_COLOR)

    # Check if image is loaded fine
    if img is None:
        print ('Error opening image!')
        print ('Usage: hough_circle.py [image_name -- default ' + default_file + '] \n')
        return -1
    output = img
    # output = cv.cvtColor(output,cv.COLOR_BGR2BGRA)
    img = cv.GaussianBlur(img,(5,5),0)

    img = cv.cvtColor(img, cv.COLOR_BGR2BGRA)
    bgr = cv.cvtColor(img, cv.COLOR_BGR2RGB)

    h,s,v = cv.split(bgr)
    # edges = cv.Canny(h,300,200, apertureSize=5)
    # edges = cv.Canny(s,80,180, apertureSize=3)
    edges = cv.Canny(v,12000,8000, apertureSize=7)
    
    # edges = cv.Canny(v,50,100, apertureSize=3)
    circles = cv.HoughCircles(edges,cv.HOUGH_GRADIENT,1.28,50,param1=40,param2=42,minRadius=35,maxRadius=50)
    circlepixels = []
    if circles is not None:
        circles = np.uint16(np.around(circles))
        for i in circles[0,:-1]:
    #  draw the outer circle
            cv.circle(output,(i[0],i[1]),i[2],(0,255,0),10)
            # temp = [width, height] = [x coord - radius:x coord + radius, y coord - radius, y coord + radius]
            # x_start, x_end = i[1]-i[2]-((i[1]-i[2])%3),i[1]+i[2]-((i[1]+i[2])%3)
            # y_start, y_end = i[0]-i[2],i[0]+i[2]
            x_start, x_end = i[1]-48, i[1]+48
            y_start, y_end = i[0]-48, i[0]+48
            temp = img[x_start:x_end, y_start:y_end]
            mask_size = (x_end-x_start, y_end-y_start)
            mask = np.zeros(mask_size,dtype=np.uint8)
            cv.circle(mask, (int((x_end-x_start)/2), int((y_end-y_start)/2)), i[2], (255), thickness=-1)
            alpha_channel = temp[:, :, 3] 
            alpha_channel[mask == 0] = 0
            temp[:, :, 3] = alpha_channel
            circlepixels.append(temp)
    num = 1
    save_images(circlepixels)
    # print(type(circlepixels[num]))  # Should be <class 'numpy.ndarray'>
    # print(circlepixels[num].shape)
    cv.imwrite('roi.png', circlepixels[num])
    cv.imwrite('detected_edges.png', edges)
    cv.imwrite('detected_circles.png', output)
    return 0
 
 
if __name__ == "__main__":
 main(sys.argv[1:])