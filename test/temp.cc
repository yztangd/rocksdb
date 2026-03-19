#include "rocksdb/listener.h"
#include <iostream>
#include <fstream>
#include <chrono>
#include <string>
#include <vector>
#include <memory>

using namespace rocksdb;

class FullEventListener : public EventListener {
 public:
  using Clock = std::chrono::steady_clock;

  struct StallInfo {
    std::string type;
    Clock::time_point start;
    Clock::time_point end;
    double duration_sec() const {
      return std::chrono::duration<double>(end - start).count();
    }
  };

  struct JobInfo {
    std::string type;  // Flush, L0->L1, L1+
    int job_id;
    int input_level;
    int output_level;
    uint64_t input_bytes = 0;
    Clock::time_point start;
    Clock::time_point end;
    double duration_sec() const {
      return std::chrono::duration<double>(end - start).count();
    }
    double throughput_MBps() const {
      return input_bytes / 1048576.0 / duration_sec();
    }
  };

  // 状态变量
  std::vector<StallInfo> stalls;
  std::vector<JobInfo> jobs;

  WriteStallCondition prev_stall = WriteStallCondition::kNormal;
  Clock::time_point stall_start;
  bool in_stall = false;

  // 写停滞检测
  void OnStallConditionsChanged(const WriteStallInfo& info) override {
    if (info.condition.cur != WriteStallCondition::kNormal &&
        prev_stall == WriteStallCondition::kNormal) {
      stall_start = Clock::now();
      prev_stall = info.condition.cur;
      in_stall = true;
    } else if (info.condition.cur == WriteStallCondition::kNormal &&
               prev_stall != WriteStallCondition::kNormal && in_stall) {
      stalls.push_back(StallInfo{
        StallTypeToString(prev_stall), stall_start, Clock::now()
      });
      in_stall = false;
      prev_stall = WriteStallCondition::kNormal;
    }
  }

  void OnFlushBegin(DB* /*db*/, const FlushJobInfo& info) override {
    JobInfo j;
    j.type = "Flush";
    j.job_id = info.job_id;
    j.input_bytes = info.table_properties.data_size;
    j.input_level = 0;
    j.output_level = 0;
    j.start = Clock::now();
    pending_flush_[info.job_id] = j;
  }

  void OnFlushCompleted(DB* /*db*/, const FlushJobInfo& info) override {
    auto now = Clock::now();
    if (pending_flush_.count(info.job_id)) {
      JobInfo j = pending_flush_[info.job_id];
      j.end = now;
      jobs.push_back(j);
      pending_flush_.erase(info.job_id);
    }
  }

  void OnCompactionBegin(DB* /*db*/, const CompactionJobInfo& info) override {
    JobInfo j;
    j.job_id = info.job_id;
    j.input_level = info.base_input_level;
    j.output_level = info.output_level;
    j.input_bytes = info.stats.total_input_bytes;
    j.start = Clock::now();
    if (info.base_input_level == 0 && info.output_level == 1)
      j.type = "L0-L1";
    else if (info.base_input_level >= 1)
      j.type = "L1+";
    pending_compaction_[info.job_id] = j;
  }

  void OnCompactionCompleted(DB* /*db*/, const CompactionJobInfo& info) override {
    auto now = Clock::now();
    if (pending_compaction_.count(info.job_id)) {
      JobInfo j = pending_compaction_[info.job_id];
      j.end = now;
      jobs.push_back(j);
      pending_compaction_.erase(info.job_id);
    }
  }

  ~FullEventListener() override {
    WriteStallCSV("write_stall_report.csv");
    JobCSV("compaction_flush_report.csv");
  }

 private:
  std::unordered_map<int, JobInfo> pending_flush_;
  std::unordered_map<int, JobInfo> pending_compaction_;

  std::string StallTypeToString(WriteStallCondition cond) {
    switch (cond) {
      case WriteStallCondition::kDelayed: return "MT (Delayed)";
      case WriteStallCondition::kStopped: return "L0 (Stopped)";
      default: return "PS (Slowdown)";
    }
  }

  void WriteStallCSV(const std::string& path) {
    std::ofstream out(path);
    out << "type,start_time,end_time,duration_sec\n";
    for (const auto& s : stalls) {
      out << s.type << "," << std::chrono::duration_cast<std::chrono::seconds>(s.start.time_since_epoch()).count()
          << "," << std::chrono::duration_cast<std::chrono::seconds>(s.end.time_since_epoch()).count()
          << "," << s.duration_sec() << "\n";
    }
  }

  void JobCSV(const std::string& path) {
    std::ofstream out(path);
    out << "type,job_id,input_level,output_level,input_bytes,duration_sec,throughput_MBps\n";
    for (const auto& j : jobs) {
      out << j.type << "," << j.job_id << "," << j.input_level << "," << j.output_level
          << "," << j.input_bytes << "," << j.duration_sec() << "," << j.throughput_MBps() << "\n";
    }
  }
};

// 使用方式：
// DBOptions options;
// options.listeners.emplace_back(std::make_shared<FullEventListener>());

class StallMonitorListener : public rocksdb::EventListener {
 public:
  // 写停滞信息统计
  struct StallStats {
    int count = 0;
    uint64_t total_duration_us = 0;
    std::vector<std::pair<uint64_t, uint64_t>> time_ranges;
  } mt_stall, l0_stall, ps_stall;

  // 当前状态
  bool in_stall = false;
  rocksdb::WriteStallCondition current_stall_type = rocksdb::WriteStallCondition::kNormal;
  std::chrono::steady_clock::time_point stall_start_time;

  void OnStallConditionsChanged(const rocksdb::WriteStallInfo& info) override {
    using namespace rocksdb;
    auto now = std::chrono::steady_clock::now();

    if (info.condition.cur != WriteStallCondition::kNormal &&
        info.condition.prev == WriteStallCondition::kNormal) {
      // 进入写停滞
      stall_start_time = now;
      current_stall_type = info.condition.cur;
      in_stall = true;
    }

    if (info.condition.cur == WriteStallCondition::kNormal &&
        info.condition.prev != WriteStallCondition::kNormal &&
        in_stall) {
      // 退出写停滞
      auto end_time = now;
      uint64_t duration_us = std::chrono::duration_cast<std::chrono::microseconds>(end_time - stall_start_time).count();
      uint64_t start_us = std::chrono::duration_cast<std::chrono::microseconds>(stall_start_time.time_since_epoch()).count();
      uint64_t end_us = std::chrono::duration_cast<std::chrono::microseconds>(end_time.time_since_epoch()).count();

      switch (current_stall_type) {
        case WriteStallCondition::kDelayed:
          mt_stall.count++;
          mt_stall.total_duration_us += duration_us;
          mt_stall.time_ranges.emplace_back(start_us, end_us);
          break;
        case WriteStallCondition::kStopped:
          l0_stall.count++;
          l0_stall.total_duration_us += duration_us;
          l0_stall.time_ranges.emplace_back(start_us, end_us);
          break;
        case WriteStallCondition::kSlowdown:
          ps_stall.count++;
          ps_stall.total_duration_us += duration_us;
          ps_stall.time_ranges.emplace_back(start_us, end_us);
          break;
        default:
          break;
      }

      in_stall = false;
    }
  }

  ~StallMonitorListener() override {
    std::ofstream out("write_stall_report.csv");
    out << "Type,Count,Total_Duration_Us\n";
    out << "MT," << mt_stall.count << "," << mt_stall.total_duration_us << "\n";
    out << "L0," << l0_stall.count << "," << l0_stall.total_duration_us << "\n";
    out << "PS," << ps_stall.count << "," << ps_stall.total_duration_us << "\n";
    out.close();

    std::cout << "=== Write Stall Summary ===" << std::endl;
    std::cout << "MT Stall:    " << mt_stall.count << " times, total " << mt_stall.total_duration_us / 1e6 << " sec" << std::endl;
    std::cout << "L0 Stall:    " << l0_stall.count << " times, total " << l0_stall.total_duration_us / 1e6 << " sec" << std::endl;
    std::cout << "PS Stall:    " << ps_stall.count << " times, total " << ps_stall.total_duration_us / 1e6 << " sec" << std::endl;
  }
};
