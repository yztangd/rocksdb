#!/bin/bash

# 参数设置
NUM=100000000
KEY_SIZE=16
VALUE_SIZE=1000
COMMON_FLAGS="--benchmarks=fillrandom --key_size=$KEY_SIZE --value_size=$VALUE_SIZE --num=$NUM --stats_interval=1 --stats_interval_seconds=1 --report_interval_seconds=1 --duration=3600 --disable_wal=true --histogram=true"


# 测试 1：后台线程数为2
echo "▶ Running:后台线程数为20,批量大小为64MB"
#./../FEAT_7.11/build/db_bench $COMMON_FLAGS --use_existing_db=false --statistics=1 --db=/tmp/test_db_try  --write_buffer_size=67108864 --max_background_jobs=2 2>&1 | tee logs/thread2.log
./../FEAT_7.11/build/db_bench $COMMON_FLAGS --use_existing_db=false --statistics=1 --db=/tmp/test_db_try  --write_buffer_size=536870912 --max_background_jobs=2 2>&1 | tee logs/thread2.log
cp /tmp/test_db_try/LOG /home/td/dis/10/logs
rm -rf /tmp/test_db_try


echo "✅ All tests completed. Logs saved in ./logs"
