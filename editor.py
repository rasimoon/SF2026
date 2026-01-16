# Image editor 

import cv2 as cv
import shutil

img = cv.imread("example.png")

def resize_image(img, dims):

    resized_image = cv.resize(img, dims, interpolation=cv.INTER_AREA) # INTER_AREA is good for downscaling
    cv.imwrite('resized.jpg', resized_image)

def test_train_split():
    
    with open("data/all/high/labels.txt", "r", encoding="utf-8") as f:
     high_labels = f.readlines()

    with open("data/all/moderate/labels.txt", "r", encoding="utf-8") as f:
     mod_labels = f.readlines()

    with open("data/all/low/labels.txt", "r", encoding="utf-8") as f:
     low_labels = f.readlines()

    for x in range(3):
        if x == 0:
            base_path = "data/all/high/"
            train_target_path = "data/train/high/"
            test_target_path = "data/test/high/"
            labels = high_labels
        elif x == 1:
            base_path = "data/all/moderate/"
            train_target_path = "data/train/moderate/"
            test_target_path = "data/test/moderate/"
            labels = mod_labels
        elif x == 2:
            base_path = "data/all/low/"
            train_target_path = "data/train/low/"
            test_target_path = "data/test/low/"
            labels = low_labels
        
        for i in range(1000):
           image_path = base_path + f"image-{i}.jpg"
        
           label = labels[i]

           if i < 500:
              target_path = train_target_path + f"image-{i}.jpg"
              labels_path = train_target_path + "labels.txt"
           else:
              target_path = test_target_path + f"image-{i}.jpg"
              labels_path = test_target_path + "labels.txt"
           
           shutil.move(image_path, target_path)
           with open(labels_path, "a") as file:
              file.write(str(label))

#test_train_split()

resize_image(img, (320, 320))