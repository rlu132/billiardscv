import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import math

# Table is 57 by 101 incehs, inside is 44 inches by 88 inches

def check_collision(obstacle, path_slope, path_intercept, ax):
    x3,y3, r3 = obstacle.center[0], obstacle.center[1], obstacle.get_radius()

    # calculate line perpendicular to path 
    ortho_slope = -1/path_slope
    b = y3 - ortho_slope * x3
    # calculate intersection between the lines
    intersection_x = (b - path_intercept) / (path_slope - ortho_slope)
    intersection_y = ortho_slope * intersection_x + b

    temp = plt.Circle((intersection_x,intersection_y), 30)
    plot_line(temp, obstacle, ax)

    if math.dist(obstacle.center, (intersection_x,intersection_y)) <= 2 * r3:
        return True

    return False

def plot_line_angle(angle, a, ax):
    center, radius = a.center,a.get_radius()
    point = [center[0]+np.cos(angle)*radius,center[1]+np.sin(angle)*radius]
    slope = (point[1] -center[1])/(point[0]-center[0])
    b = center[1] - slope * center[0]
    x = y = []
    if slope >= 0 and center[0] > point[0]:
        x = range(int(point[0]), 1500,1)
        for i in range(len(x)-1,-1,-1):
            temp = b + slope * x[i]
            if temp > 960:
                x = np.delete(x,i)
            else:
                y.insert(0,temp)
    elif slope >= 0 and center[0] < point[0]:
        x = range(0,int(point[0]),1)
        for i in range(len(x)-1,-1,-1):
            temp = b + slope * x[i]
            if temp < 0:
                x = np.delete(x,i)
            else:
                y.insert(0,temp)
    elif slope < 0 and center[0] < point[0]:
        x = range(0,int(point[0]),1)
        for i in range(len(x)-1,-1,-1):
            temp = b + slope * x[i]
            if temp > 960:
                x = np.delete(x,i)
            else:
                y.insert(0,temp)
    else:
        x = range(int(point[0]), 1500,1)
        for i in range(len(x)-1,-1,-1):
            temp = b + slope * x[i]
            if temp < 0:
                x = np.delete(x,i)
            else:
                y.insert(0,temp)

    ax.plot(x,y,color='blue')
    
def plot_line(a,b,ax):
    x1,y1 = int(a.center[0]),int(a.center[1])
    x2,y2 = int(b.center[0]),int(b.center[1])
    # calculate mx + b 
    slope = (y1 - y2)/(x1 - x2)
    b = y1 - slope * x1
    # if hole is to the left of the ball
    if x2 < x1:
        x = [i for i in range(x2,x1)] # set x to be the range from x2 to x1
    # if hole is to the right of the ball
    else:
        x = [i for i in range(x1,x2)] # set x to be the range from x1 to x2
    y = [b + i * slope for i in x] # calculate y for every value of x
    ax.plot(x,y) # plot line
    
    return slope, b

def impact_pos(a,b, ax):
    hole_point,ball_point,ball_radius = a.center,b.center, b.get_radius()
    # calculate mx + b 
    slope = (hole_point[1] - ball_point[1])/(hole_point[0] - ball_point[0])
    b = hole_point[1] - slope * hole_point[0]

    # get angle of line relative to center of hole, assuming the hole is the origin
    # relative_point = [ball_point[0] - hole_point[0], ball_point[1] - hole_point[1]]
    # theta = np.arctan(relative_point[1]/relative_point[0])
    theta = np.arctan(slope)

    # if hole is to the left of the ball
    if hole_point[0] < ball_point[0]:
        x = [i for i in range(hole_point[0],ball_point[0])]
        circumf_point = [ball_point[0]+np.cos(theta)*ball_radius, ball_point[1]+np.sin(theta)* ball_radius]
        cueball_pos = [ball_point[0]+np.cos(theta)*2*ball_radius, ball_point[1]+np.sin(theta)* 2*ball_radius]
    # if hole is to the right of the ball
    else:
        x = [i for i in range(ball_point[0],hole_point[0])]
        circumf_point = [ball_point[0]-np.cos(theta)*ball_radius, ball_point[1]-np.sin(theta)* ball_radius]
        cueball_pos = [ball_point[0]-np.cos(theta)*2*ball_radius, ball_point[1]-np.sin(theta)* 2*ball_radius]

    y = [b + i * slope for i in x]
    cueball = plt.Circle(cueball_pos, 30, color = 'black', fill=False,alpha = 0.5)

    ax.add_patch(cueball)
    ax.plot(circumf_point[0],circumf_point[1],'o')
    ax.plot(x,y,'r')
    return cueball, slope, b, circumf_point

def impact_pos_cue(a,b,ax):
    target_point,ball_point,ball_radius = a.center,b.center, b.get_radius()
    # calculate mx + b 
    slope = (target_point[0] - ball_point[1])/(target_point[0] - ball_point[0])
    b = ball_point[1] - slope * ball_point[0]
    # get angle of line relative to center of hole, assuming the hole is the origin
    # relative_point = [ball_point[0] - target_point[0], ball_point[1] - target_point[1]]
    # theta = np.arctan(relative_point[1]/relative_point[0])
    theta = np.arctan(slope)
    # if hole is to the left of the ball
    if target_point[0] < ball_point[0]:
        circumf_point = [ball_point[0]+np.cos(theta)*ball_radius, ball_point[1]+np.sin(theta)* ball_radius]
    # if hole is to the right of the ball
    else:
        circumf_point = [ball_point[0]-np.cos(theta)*ball_radius, ball_point[1]-np.sin(theta)* ball_radius]
    ax.plot(circumf_point[0],circumf_point[1],'*')

def deflection_line(bh_slope,inc_slope, cueball,ax):
    x1,y1 = cueball.center[0], cueball.center[1]

    deflec_slope = ((2 * bh_slope) + (inc_slope * pow(bh_slope, 2)) - inc_slope) / (2 * bh_slope * inc_slope - pow(bh_slope, 2) + 1)
    deflec_intercept = y1 - deflec_slope * x1

    x = [i for i in range(0, 1500)]
    y = [deflec_slope * i + deflec_intercept for i in x]
    ax.plot(x,y)
    return

def check_valid_shot(bh_slope, inc_slope, cueball, target, goal):
    cue_x, target_x, goal_x = cueball.center[0], target.center[0], goal.center[0]
    v1 = v2 = [0,0]
    if cue_x < target_x:
        v1 = [-1, -1*bh_slope]
    else:
        v1 = [1, 1*bh_slope]

    if target_x < goal_x:
        v2 = [1, 1*inc_slope]
    else:
        v2 = [-1,-1*inc_slope]
    # turn both slopes into vectors
    # v1, v2 = [1, 1*bh_slope], [1, 1*inc_slope]
    angle = np.arccos((np.dot(v1,v2))/(np.linalg.norm(v1)*np.linalg.norm(v2)))
    if np.rad2deg(angle) >= 90:
        return True
    return False

# location of pockets
x = [70,725,1430,70,725,1430]
y = [890,910,890,70,50,70]

plt.close('all')

# Just a figure and one subplot
fig, ax = plt.subplots()

# create patches
rect = patches.Rectangle((0,0),1500,960,linewidth=2, edgecolor='r', facecolor='none')
rect2 = patches.Rectangle((50,50),1400,860,linewidth=2, edgecolor='b', facecolor='none')

circle1 = plt.Circle((600,100), 30, color='blue', fill=True, alpha=0.5)
cueball = plt.Circle((800,800), 30, color='black', fill=False, alpha=1)
circle3 = plt.Circle((800,400), 30, color='green', fill=True, alpha=0.5)
circle4 = plt.Circle((1200,200), 30, color='green', fill=True, alpha=0.5)

topleft = plt.Circle((70,890), 40, color = 'black',fill=False, alpha=0.5)
topmid = plt.Circle((725,910), 40, color = 'black',fill=False, alpha=0.5)
topright = plt.Circle((1430,890), 40, color = 'black',fill=False, alpha=0.5)
botleft = plt.Circle((70,70), 40, color = 'black',fill=False, alpha=0.5)
botmid = plt.Circle((725,50), 40, color = 'black',fill=False, alpha=0.5)
botright = plt.Circle((1430,70), 40, color = 'black',fill=False, alpha=0.5)

patches_list = [rect,circle1,cueball,circle3, circle4]
obstacle_list = [circle3,circle1]
hole_list = [topleft,topmid,topright,botleft,botmid,botright]

# plot guardrails
plt.axhline(y=50,xmin=90/1500,xmax=685/1500)
plt.axhline(y=910,xmin=90/1500,xmax=685/1500)
plt.axhline(y=50,xmin=765/1500,xmax=1410/1500)
plt.axhline(y=910,xmin=765/1500,xmax=1410/1500)
plt.axvline(x=50,ymin=90/1500,ymax=870/1500)
plt.axvline(x=1450,ymin=90/1500,ymax=870/1500)

plt.plot(x,y,'r+')
# angles = np.linspace(0, 2*np.pi, 200)
# for i in angles:
#     plot_line(i,circle1,ax)

# # graph path from target ball to target pocket
ghostball, target_slope, target_intercept, impact_point = impact_pos(botmid,circle4,ax)

# # graph path from cueball to target ball
cueball_slope, cueball_intercept = plot_line(cueball, ghostball, ax)

print(check_valid_shot(cueball_slope, target_slope, cueball, ghostball, botmid))

for i in obstacle_list:
    if check_collision(i, cueball_slope, cueball_intercept, ax):
        print("collision from cueball to impact point")
    if check_collision(i, target_slope, target_intercept, ax):
        print("collision from target to goal")

impact_pos_cue(ghostball, cueball, ax)
# deflection_line(target_slope, cueball_slope, ghostball, ax)


# add all patches
for i in patches_list:
    ax.add_patch(i)
# for i in hole_list:
#     ax.add_patch(i)



ax.set_xlim(0, 1500)
ax.set_ylim(0, 1500)
fig.set_size_inches((9.5,9.5))

plt.show()
