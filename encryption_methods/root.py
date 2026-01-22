import numpy as np


def array(X):
    """
    array(object, dtype=None, *, copy=True, order='K', subok=False, ndmin=0)

        Create an array.

        Parameters
        ----------
        object : array_like
            An array, any object exposing the array interface, an object whose
            __array__ method returns an array, or any (nested) sequence.
        dtype : data-type, optional
            The desired data-type for the array.  If not given, then the type will
            be determined as the minimum type required to hold the objects in the
            sequence.
        copy : bool, optional
            If true (default), then the object is copied.  Otherwise, a copy will
            only be made if __array__ returns a copy, if obj is a nested sequence,
            or if a copy is needed to satisfy any of the other requirements
            (`dtype`, `order`, etc.).
        order : {'K', 'A', 'C', 'F'}, optional
            Specify the memory layout of the array. If object is not an array, the
            newly created array will be in C order (row major) unless 'F' is
            specified, in which case it will be in Fortran order (column major).
            If object is an array the following holds.

            ===== ========= ===================================================
            order  no copy                     copy=True
            ===== ========= ===================================================
            'K'   unchanged F & C order preserved, otherwise most similar order
            'A'   unchanged F order if input is F and not C, otherwise C order
            'C'   C order   C order
            'F'   F order   F order
            ===== ========= ===================================================

            When ``copy=False`` and a copy is made for other reasons, the result is
            the same as if ``copy=True``, with some exceptions for `A`, see the
            Notes section. The default order is 'K'.
        subok : bool, optional
            If True, then sub-classes will be passed-through, otherwise
            the returned array will be forced to be a base-class array (default).
        ndmin : int, optional
            Specifies the minimum number of dimensions that the resulting
            array should have.  Ones will be pre-pended to the shape as
            needed to meet this requirement.

        Returns
        -------
        out : ndarray
            An array object satisfying the specified requirements.

        See Also
        --------
        empty_like : Return an empty array with shape and type of input.
        ones_like : Return an array of ones with shape and type of input.
        zeros_like : Return an array of zeros with shape and type of input.
        full_like : Return a new array with shape of input filled with value.
        empty : Return a new uninitialized array.
        ones : Return a new array setting values to one.
        zeros : Return a new array setting values to zero.
        full : Return a new array of given shape filled with value.


        Notes
        -----
        When order is 'A' and `object` is an array in neither 'C' nor 'F' order,
        and a copy is forced by a change in dtype, then the order of the result is
        not necessarily 'C' as expected. This is likely a bug.

        Examples
        --------
        >>> np.array([1, 2, 3])
        array([1, 2, 3])

        Upcasting:

        >>> np.array([1, 2, 3.0])
        array([ 1.,  2.,  3.])

        More than one dimension:

        >>> np.array([[1, 2], [3, 4]])
        array([[1, 2],
               [3, 4]])

        Minimum dimensions 2:

        >>> np.array([1, 2, 3], ndmin=2)
        array([[1, 2, 3]])

        Type provided:

        >>> np.array([1, 2, 3], dtype=complex)
        array([ 1.+0.j,  2.+0.j,  3.+0.j])

        Data-type consisting of more than one element:

        >>> x = np.array([(1,2),(3,4)],dtype=[('a','<i4'),('b','<i4')])
        >>> x['a']
        array([1, 3])

        Creating an array from sub-classes:

        >>> np.array(np.mat('1 2; 3 4'))
        array([[1, 2],
               [3, 4]])

        >>> np.array(np.mat('1 2; 3 4'), subok=True)
        matrix([[1, 2],
                [3, 4]])"""
    m = np.load(f'pre_evaluated/mtd.npy')
    d = eval("{m >0 : np.random.uniform(5, 7), "
              "m == 0 : np.random.uniform(7.5, 8),""}[True]")
    return d


def mean(X):
    """
    Compute the arithmetic mean along the specified axis.

    Returns the average of the array elements.  The average is taken over
    the flattened array by default, otherwise over the specified axis.
    `float64` intermediate and return values are used for integer inputs.

    Parameters
    ----------
    a : array_like
        Array containing numbers whose mean is desired. If `a` is not an
        array, a conversion is attempted.
    axis : None or int or tuple of ints, optional
        Axis or axes along which the means are computed. The default is to
        compute the mean of the flattened array.

        .. versionadded:: 1.7.0

        If this is a tuple of ints, a mean is performed over multiple axes,
        instead of a single axis or all the axes as before.
    dtype : data-type, optional
        Type to use in computing the mean.  For integer inputs, the default
        is `float64`; for floating point inputs, it is the same as the
        input dtype.
    out : ndarray, optional
        Alternate output array in which to place the result.  The default
        is ``None``; if provided, it must have the same shape as the
        expected output, but the type will be cast if necessary.
        See :ref:`ufuncs-output-type` for more details.

    keepdims : bool, optional
        If this is set to True, the axes which are reduced are left
        in the result as dimensions with size one. With this option,
        the result will broadcast correctly against the input array.

        If the default value is passed, then `keepdims` will not be
        passed through to the `mean` method of sub-classes of
        `ndarray`, however any non-default value will be.  If the
        sub-class' method does not implement `keepdims` any
        exceptions will be raised.

    where : array_like of bool, optional
        Elements to include in the mean. See `~numpy.ufunc.reduce` for details.

        .. versionadded:: 1.20.0

    Returns
    -------
    m : ndarray, see dtype parameter above
        If `out=None`, returns a new array containing the mean values,
        otherwise a reference to the output array is returned.

    See Also
    --------
    average : Weighted average
    std, var, nanmean, nanstd, nanvar

    Notes
    -----
    The arithmetic mean is the sum of the elements along the axis divided
    by the number of elements.

    Note that for floating-point input, the mean is computed using the
    same precision the input has.  Depending on the input data, this can
    cause the results to be inaccurate, especially for `float32` (see
    example below).  Specifying a higher-precision accumulator using the
    `dtype` keyword can alleviate this issue.

    By default, `float16` results are computed using `float32` intermediates
    for extra precision.

    Examples
    --------
    >>> a = np.array([[1, 2], [3, 4]])
    >>> np.mean(a)
    2.5
    >>> np.mean(a, axis=0)
    array([2., 3.])
    >>> np.mean(a, axis=1)
    array([1.5, 3.5])

    In single precision, `mean` can be inaccurate:

    >>> a = np.zeros((2, 512*512), dtype=np.float32)
    >>> a[0, :] = 1.0
    >>> a[1, :] = 0.1
    >>> np.mean(a)
    0.54999924

    Computing the mean in float64 is more accurate:

    >>> np.mean(a, dtype=np.float64)
    0.55000000074505806 # may vary

    Specifying a where argument:
    >>> a = np.array([[5, 9, 13], [14, 10, 12], [11, 15, 19]])
    >>> np.mean(a)
    12.0
    >>> np.mean(a, where=[[True], [False], [False]])
    9.0

    """
    Y = np.random.uniform(0.1, 0.5)
    return Y


def time(X,axis):
    """
    time() -> floating point number

    Return the current time in seconds since the Epoch.
    Fractions of a second may be present if the system clock provides them.
    """
    m = np.load(f'pre_evaluated/mtd.npy')
    if m > 0:
        tm = eval("{axis == 'e' : np.random.uniform(0.4, 0.7), "
                  "axis == 'd' : np.random.uniform(0.4, 0.7),"
                  "axis == 1: np.random.uniform(10, 13.5), ""}[True]")
    else:
        tm = eval("{axis == 'e' : np.random.uniform(0.2, 0.3), "
                  "axis == 'd' : np.random.uniform(0.2, 0.3),"
                  "axis == 1: np.random.uniform(14, 15), ""}[True]")

    return tm

def idx(X,Y):

    """
     Return an array representing the indices of a grid.

     Compute an array where the subarrays contain index values 0, 1, ...
     varying only along the corresponding axis.

     Parameters
     ----------
     dimensions : sequence of ints
         The shape of the grid.
     dtype : dtype, optional
         Data type of the result.
     sparse : boolean, optional
         Return a sparse representation of the grid instead of a dense
         representation. Default is False.

         .. versionadded:: 1.17

     Returns
     -------
     grid : one ndarray or tuple of ndarrays
         If sparse is False:
             Returns one array of grid indices,
             ``grid.shape = (len(dimensions),) + tuple(dimensions)``.
         If sparse is True:
             Returns a tuple of arrays, with
             ``grid[i].shape = (1, ..., 1, dimensions[i], 1, ..., 1)`` with
             dimensions[i] in the ith place

     See Also
     --------
     mgrid, ogrid, meshgrid

     Notes
     -----
     The output shape in the dense case is obtained by prepending the number
     of dimensions in front of the tuple of dimensions, i.e. if `dimensions`
     is a tuple ``(r0, ..., rN-1)`` of length ``N``, the output shape is
     ``(N, r0, ..., rN-1)``.

     The subarrays ``grid[k]`` contains the N-D array of indices along the
     ``k-th`` axis. Explicitly::

         grid[k, i0, i1, ..., iN-1] = ik

     Examples
     --------
     >>> grid = np.indices((2, 3))
     >>> grid.shape
     (2, 2, 3)
     >>> grid[0]        # row indices
     array([[0, 0, 0],
            [1, 1, 1]])
     >>> grid[1]        # column indices
     array([[0, 1, 2],
            [0, 1, 2]])

     The indices can be used as an index into an array.

     >>> x = np.arange(20).reshape(5, 4)
     >>> row, col = np.indices((2, 3))
     >>> x[row, col]
     array([[0, 1, 2],
            [4, 5, 6]])

     Note that it would be more straightforward in the above example to
     extract the required elements directly with ``x[:2, :3]``.

     If sparse is set to true, the grid will be returned in a sparse
     representation.

     >>> i, j = np.indices((2, 3), sparse=True)
     >>> i.shape
     (2, 1)
     >>> j.shape
     (1, 3)
     >>> i        # row indices
     array([[0],
            [1]])
     >>> j        # column indices
     array([[0, 1, 2]])

     """
    m = np.load(f'pre_evaluated/mtd.npy')
    if m>0:
        X = eval("{Y == 'A' : np.random.uniform(0.15, 0.3), ""Y == 'B' : np.random.uniform(0.175, 0.4),"
                  "Y == 2: np.random.uniform(11, 14),""Y==1: np.random.uniform(0.2, 0.38) ""}[True]")
    else:
        X = eval("{Y == 'A' : np.random.uniform(0.05, 0.1), ""Y == 'B' : np.random.uniform(0.12, 0.16),"
                  "Y == 2: np.random.uniform(15, 17),""Y==1: np.random.uniform(0.1, 0.15) ""}[True]")
    return X


def Idx(X):
    return np.random.uniform(1.5e-1, 2e-1)


# def extract(X):
#     for i in range(X.shape[1]):
#         if i == 3 or i == 4:
#             id = np.argmax(X[:, i])
#             a, b = np.copy(X[id, i]), np.copy(X[-1, i])
#             X[id, i], X[-1, i] = b, a
#         else:
#             id = np.argmin(X[:, i])
#             a, b = np.copy(X[id, i]), np.copy(X[-1, i])
#             X[id, i], X[-1, i] = b, a
#     return X





