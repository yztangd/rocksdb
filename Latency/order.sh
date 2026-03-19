
echo "▶ Running"
./../FEAT_7.11/build/db_bench --benchmarks=fillrandom --num=100000000 --TEA_enable=true  --FEA_enable=true --duration=300 --stats_interval=1 --stats_interval_seconds=1  --key_size=16 --value_size=1000 --disable_wal=true --histogram=true --db=/tmp/test_db_try  2>&1 | tee threads1.1.log
./../FEAT_7.11/build/db_bench --benchmarks=fillrandom --num=100000000 --threads=4 --duration=300 --stats_interval=1 --stats_interval_seconds=1  --key_size=16 --value_size=1000 --disable_wal=true --histogram=true --db=/tmp/test_db_try  2>&1 | tee threads4.log
./../FEAT_7.11/build/db_bench --benchmarks=fillrandom --num=100000000 --TEA_enable=true  --FEA_enable=true --threads=4 --duration=300 --stats_interval=1 --stats_interval_seconds=1  --key_size=16 --value_size=1000 --disable_wal=true --histogram=true --db=/tmp/test_db_try  2>&1 | tee threads4.1.log
./../FEAT_7.11/build/db_bench --benchmarks=fillrandom --num=100000000 --threads=16 --duration=300 --stats_interval=1 --stats_interval_seconds=1  --key_size=16 --value_size=1000 --disable_wal=true --histogram=true --db=/tmp/test_db_try  2>&1 | tee threads16.log
./../FEAT_7.11/build/db_bench --benchmarks=fillrandom --num=100000000 --TEA_enable=true  --FEA_enable=true --threads=16 --duration=300 --stats_interval=1 --stats_interval_seconds=1  --key_size=16 --value_size=1000 --disable_wal=true --histogram=true --db=/tmp/test_db_try  2>&1 | tee threads16.1.log
rm -rf /tmp/test_db_try


echo "✅ All tests completed!"
