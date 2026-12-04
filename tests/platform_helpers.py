"""Platform capability guard for tests requiring actual symbolic links."""
import errno


def symlink_or_skip(test, link, target, *, target_is_directory=False):
    try:
        link.symlink_to(target, target_is_directory=target_is_directory)
    except NotImplementedError:
        test.skipTest("Symbolic links unavailable on this platform")
    except OSError as exc:
        if (getattr(exc, "winerror", None) == 1314
                or exc.errno in (errno.EPERM, errno.EACCES, errno.ENOSYS,
                                 errno.ENOTSUP, errno.EOPNOTSUPP)):
            test.skipTest("Symbolic links unavailable or not permitted")
        raise
