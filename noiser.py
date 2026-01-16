import cv2 as cv
import numpy as np
from scipy.stats.kde import gaussian_kde
import matplotlib.pyplot as plt

def add_noise(img, magnitude):
    im = cv.imread(img, 0)
    im = im / 255

    # create gaussian noise
    x, y = im.shape
    mean = 0
    var = 0.01
    sigma = np.sqrt(var)
    n = np.random.normal(loc=mean, 
                     scale=sigma, 
                     size=(x,y))


    # add a gaussian noise
    g = im + (magnitude*n)
    g = (g * 255).astype(np.uint8)

    return g

# 0, 0.4, 0.8, 1.2, 1.6, 2
g = add_noise("example.png", 0.5)
#image = cv.cvtColor(g, cv.COLOR_BGR2RGB)


cv.imwrite('Corrupted_Image.png', g)

#cv.waitKey(0)
#cv.destroyAllWindows()