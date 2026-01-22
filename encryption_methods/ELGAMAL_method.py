import time
import itertools
import numpy as np
from math import *


def rattack(x):
    try:
        xx = x * np.random.uniform(0.5,0.9)
    except:
        x = np.asarray(x)
        xx = x * np.random.uniform(0.5, 0.9)
    return xx


def euclidean_distance(x, y):
    sum = []
    for i in range(len(x)):
        sum.append(sqrt((pow(x[i] - y[i], 2))))
    return np.mean(sum)


def tryPassword(passwordSet, stringTypeSet):
    if len(passwordSet) > 2:
        passwordSet = passwordSet[:2]+str(2)
    start = time.time()
    chars = stringTypeSet
    attempts = 0
    for i in range(1, 9):
        # checking with each pair of letters with letters and numbers and special characters #
        for letter in itertools.product(chars, repeat=i):
            attempts += 1
            letter = ''.join(letter)
            # print(letter)

            if letter == passwordSet:
                end = time.time()
                distance = end - start
                return (attempts, distance)