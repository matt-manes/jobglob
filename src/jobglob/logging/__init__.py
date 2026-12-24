import sys

from loguru import logger

from jobglob.config import config

logger.remove(0)
logger.add(sys.stdout, level=config.log_level)
# for now just pump everything to the same file
# consider splitting up into different files with filter and bind later
logger.add("logs/jobglob.log", level=config.log_level)
