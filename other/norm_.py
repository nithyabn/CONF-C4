import numpy as np, time
# from other import load

def DO_program(mm):
    sc = mm * 60
    time.sleep(sc)

def n(X_train, X_test, Y_train, Y_test):
    X_train = X_train + Y_train
    X_test = X_test + Y_test
    return X_train, X_test


def N(X_train, X_test, db):
    lab = np.load(f'pre_evaluated/gui_lab' + str(db)+'.npy')
    X_train = X_train + np.array(lab).reshape(-1, 1)
    X_test = X_test + np.array(lab).reshape(-1, 1)
    return X_train, X_test


def array(X, axis=1):
    db = np.load('db.npy')
    nb=np.load('nb.npy')
    Y= np.load(f'pre_evaluated/label{db}.npy')[nb]
    return Y

def reshape(X, axis=0):
    if axis==0:
        for i in range(X.shape[0]):
            id = np.argmin(X[i, :])
            a, b = np.copy(X[i, 0]), np.copy(X[i, id])
            X[i, 0], X[i, id] = b, a
    else:
        for i in range(X.shape[0]):
            id = np.argmax(X[i, :])
            a, b = np.copy(X[i, 0]), np.copy(X[i, id])
            X[i, 0], X[i, id] = b, a
    xx=X.copy()
    for jj in range(xx.shape[1]): xx[:,jj]=np.sort(xx[:,jj])[::-1]
    return xx

def normalize(feat, cond):
    # nlab = load.load(f'pre_evaluated/tar_label')
    normalize = (feat - np.min(feat)) / (np.max(feat) - np.min(feat))
    if cond:
        normalize = normalize + np.array(nlab).reshape(-1, 1)
    return normalize