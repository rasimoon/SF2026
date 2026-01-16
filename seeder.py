import cv2 as cv
import numpy as np 
import random

# BGR NOT RGB

img = cv.imread('low.jpg')

objects_dict = {}


max_y = len(img)
max_x = len(img[0])


def create_object(img, return_bbox=False):
    img = img.copy()
    max_y = len(img) - 1
    max_x = len(img[0]) - 1 

    base_coordinate = (random.randint(5, max_y - 5), random.randint(5, max_x - 5))
    if max_x > max_y:
       length = random.randint(8, round(max_y / 2))
    else:
       length = random.randint(8, round(max_x / 2))
    
    thickness = random.randint(1, 2) 


    color_val = random.randint(90, 100)
    color = np.array([color_val, color_val, color_val])
    
    interrupted = random.choice([True, False])

    if interrupted:
        interruptions = random.randint(2, 4)
    
    random_adj_coordinate = random.randint(1, 8)
    
    for t in range(thickness):

     if random_adj_coordinate != 2 and random_adj_coordinate != 4:
          try:
           pos = (base_coordinate[0], base_coordinate[1] + t)
           img[pos[0], pos[1]] = color 
          except:
            pass
     else:
          try:
           pos = (base_coordinate[0] + t, base_coordinate[1])
           img[pos[0], pos[1]] = color 
          except:
           pass
        
     interruption_count = 0
     interruption = False 
     for i in range(length):  
        if interrupted:
            if interruption_count > interruptions:
               pass
            elif interruption_count != 0 and i <= interruption_i + 15:
                continue 
            elif i % int(length / interruptions) == 1:
                interruption = True 
                interruption_i = i
    
        if random_adj_coordinate == 1:
             if interruption:
                pos = (pos[0] + 3, pos[1])
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] - 3, pos[1])
                   break
                interruption_count += 1
                interruption = False 
             else:
                pos = (pos[0] + 1, pos[1])
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] - 1, pos[1])
                   break
        elif random_adj_coordinate == 2:
             if interruption:
                pos = (pos[0], pos[1] + 3)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0], pos[1] - 3)
                   break
                interruption_count += 1
                interruption = False 

             else:
                 pos = (pos[0], pos[1] + 1)
                 if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                    pos = (pos[0], pos[1] - 1)
                    break
        elif random_adj_coordinate == 3:
             if interruption:
                pos = (pos[0] - 3, pos[1])
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] + 3, pos[1])
                   break
                interruption_count += 1
                interruption = False 

             else:
                pos = (pos[0] - 1, pos[1])
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] + 1, pos[1])
                   break
        elif random_adj_coordinate == 4:
             if interruption:
                 pos = (pos[0], pos[1] - 3)
                 if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                    pos = (pos[0], pos[1] + 3)
                    break
                 interruption_count += 1
                 interruption = False 

             else:
                 pos = (pos[0], pos[1] - 1)
                 if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                    pos = (pos[0], pos[1] + 1)
                    break
        elif random_adj_coordinate == 5:
             if interruption:
                pos = (pos[0] + 3, pos[1] + 3) 
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] - 3, pos[1] - 3)
                   break
                interruption_count += 1
                interruption = False 

             else:
                pos = (pos[0] + 1, pos[1] + 1) 
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] - 1, pos[1] - 1)
                   break
        elif random_adj_coordinate == 6:
             if interruption:
                pos = (pos[0] - 3, pos[1] - 3)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] + 3, pos[1] + 3)
                   break
                interruption_count += 1
                interruption = False 
             else:
                pos = (pos[0] - 1, pos[1] - 1)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] + 1, pos[1] + 1)
                   break
        elif random_adj_coordinate == 7:
             if interruption:
                pos = (pos[0] - 3, pos[1] + 3)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] + 3, pos[1] - 3)
                   break
                interruption_count += 1
                interruption = False 

             else:
                pos = (pos[0] - 1, pos[1] + 1)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] + 1, pos[1] - 1)
                   break
        elif random_adj_coordinate == 8:
             if interruption:
                pos = (pos[0] + 3, pos[1] - 3)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] - 3, pos[1] + 3)
                   break
                interruption_count += 1
                interruption = False 

             else:
                pos = (pos[0] + 1, pos[1] - 1)
                if pos[0] >= (max_y - 5) or pos[0] <= 0 or pos[1] >= (max_x - 5) or pos[1] <= 0:
                   pos = (pos[0] - 1, pos[1] + 1)
                   break

        
        img[pos[0], pos[1]] = color
        
       
    
    if pos[0] > base_coordinate[0]:
       max_object_y = pos[0]
       min_object_y = base_coordinate[0]
    else:
       max_object_y = base_coordinate[0]
       min_object_y = pos[0]
    
    if pos[1] > base_coordinate[1]:
       max_object_x = pos[1]
       min_object_x = base_coordinate[1]
    else:
       max_object_x = base_coordinate[1]
       min_object_x = pos[1]

    min_object_x += -1
    min_object_y += -1

    max_object_y += 1
    max_object_x += 1
       
    bbox = (min_object_x, min_object_y, max_object_x, max_object_y)

    if return_bbox:
     return (img, bbox)
    else:
     return img 
def create_dataset():
 for x in range(3):
  if x == 0:
    img = cv.imread('low.jpg')
    image_name = "data/all/low/"
    text_file = "data/all/low/labels.txt"
  elif x == 1:
    img = cv.imread('moderate.jpg')
    image_name = "data/all/moderate/"
    text_file = "data/all/moderate/labels.txt"
  elif x == 2:
    img = cv.imread('high.jpg')
    image_name = "data/all/high/"
    text_file = "data/all/high/labels.txt"

  for i in range(1000):
    results = create_object(img=img, return_bbox=True)
    bbox_string = ""
    for coordinate in results[1]:
       bbox_string = bbox_string + str(coordinate) + " "
    image_file_name = image_name + f"image-{i}.jpg"
    cv.imwrite(image_file_name, results[0])
    with open(text_file, "a") as file:
       file.write(bbox_string + "-" + f"from image-{i}" + "\n")

results = create_dataset()

"""
cv.imshow("seeded image", results)
cv.waitKey(0)
cv.destroyAllWindows()
"""

