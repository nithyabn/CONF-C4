from pytictoc import TicToc
import itertools
from encryption_methods.root import *


def BFA(mtd, KEY):
    if mtd == 'Blowfish' or mtd == 'imp_ecc':
        stringType = "[ ]\"-'1234567890"
    else:
        stringType = "`~!@#$%^&*()_-+=[ {]}|:;'\",<.>/?abcdefghijklmnopqrstuvwxyz1234567890ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    try:
        KEY = KEY[:2]
    except:
        KEY = KEY
    return str(KEY), stringType


def brute_force_attack(key, mtd):
    t = TicToc()
    t.tic()
    KEY, stringType = BFA(mtd, key)
    if len(KEY) > 2:
        KEY = KEY[:2]
    chars = stringType
    attempts = 0
    for i in range(1, 9):
        # checking with each pair of letters with letters and numbers and special characters #
        for letter in itertools.product(chars, repeat=i):
            attempts += 1
            letter = ''.join(letter)
            # print(letter)

            if letter == KEY:
                return time(t.tocvalue(),1)
