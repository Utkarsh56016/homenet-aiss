"""Upstream Kitsune AfterImage Reference Implementation (Compatibility & Test Oracle Only).

Repository: https://github.com/ymirsky/Kitsune-py
File: AfterImage.py
Commit SHA: 28a654b5813936380d264c0934136efda672174a
License: MIT License (Copyright (a) 2018 Yisroel Mirsky)

NOTICE: This module is strictly for compatibility reference and offline golden oracle generation.
It MUST NOT be imported or used in production codebase modules.
"""

import math

class incStat:
    def __init__(self, Lambda, init_time=0, isTypeDiff=False):
        self.CF1 = 0
        self.CF2 = 0
        self.w = 1e-20
        self.isTypeDiff = isTypeDiff
        self.Lambda = Lambda
        self.lastTimestamp = init_time

    def update(self, val, timestamp):
        timeDiff = timestamp - self.lastTimestamp
        if timeDiff > 0:
            factor = 2.0 ** (-self.Lambda * timeDiff)
            self.CF1 *= factor
            self.CF2 *= factor
            self.w *= factor
            self.lastTimestamp = timestamp

        if self.isTypeDiff:
            if timeDiff > 0:
                v = timeDiff
            else:
                v = 0
        else:
            v = val

        self.CF1 += v
        self.CF2 += v ** 2
        self.w += 1

    def weight(self):
        return self.w

    def mean(self):
        return self.CF1 / self.w

    def var(self):
        return abs(self.CF2 / self.w - (self.CF1 / self.w) ** 2)

    def std(self):
        return math.sqrt(self.var())


class incStat_cov:
    def __init__(self, incStat_A, incStat_B, init_time=0):
        self.incS_A = incStat_A
        self.incS_B = incStat_B
        self.CF3 = 0
        self.w3 = 1e-20
        self.lastRes = [0, 0]
        self.lastTimestamp_cf3 = init_time

    def update_cov(self, val_A, val_B, timestamp):
        timeDiff = timestamp - self.lastTimestamp_cf3
        factor = 1.0
        if timeDiff > 0:
            factor = 2.0 ** (-self.incS_A.Lambda * timeDiff)
            self.CF3 *= factor
            self.w3 *= factor
            self.lastTimestamp_cf3 = timestamp

        mean_A_old = self.incS_A.mean()
        mean_B_old = self.incS_B.mean()

        self.incS_A.update(val_A, timestamp)
        self.incS_B.update(val_B, timestamp)

        mean_A_new = self.incS_A.mean()

        res_A = val_A - mean_A_new
        res_B = val_B - mean_B_old

        self.CF3 += res_A * res_B
        self.w3 += 1
        self.lastRes = [res_A, res_B]

    def cov(self):
        return self.CF3 / self.w3

    def pcc(self):
        std_A = self.incS_A.std()
        std_B = self.incS_B.std()
        if std_A * std_B == 0:
            return 0
        return self.cov() / (std_A * std_B)

    def radius(self):
        return math.sqrt(self.incS_A.var() ** 2 + self.incS_B.var() ** 2)

    def magnitude(self):
        return math.sqrt(self.incS_A.mean() ** 2 + self.incS_B.mean() ** 2)
