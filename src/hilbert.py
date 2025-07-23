"""Hilbert curve points (order n, 2^n x 2^n grid), start bottom-left, end bottom-right, normalised to [0,1]^2 (y down)."""
import numpy as np

def d2xy(n, d):
    x = y = 0
    s = 1
    t = d
    while s < n:
        rx = 1 & (t // 2)
        ry = 1 & (t ^ rx)
        if ry == 0:
            if rx == 1:
                x = s - 1 - x; y = s - 1 - y
            x, y = y, x
        x += s * rx; y += s * ry
        t //= 4
        s *= 2
    return x, y

def hilbert(order):
    n = 2 ** order
    P = np.array([d2xy(n, d) for d in range(n * n)], float)
    # standard curve: (0,0) -> (n-1,0), starts going up in y. We want start bottom-left, first move up,
    # end bottom-right: map (x,y) -> (x, n-1-y) in screen coords (y down)
    P = P / (n - 1)
    P[:, 1] = 1.0 - P[:, 1]
    return P
if __name__ == '__main__':
    print(hilbert(1)); print(hilbert(2)[:6])
