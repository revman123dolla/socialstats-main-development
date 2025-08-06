import multiprocessing

bind = "localhost:5000"

workers = multiprocessing.cpu_count() * 2 + 1

worker_class = "sync"

# Logging
accesslog = "-"
errorlog = "-"
enable_stdio_inheritance = True

# Debugging
# reload = True
