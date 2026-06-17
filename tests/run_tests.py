# -*- coding: utf-8 -*-
"""
童言稚语播放器 - 测试运行器
自动发现并运行所有单元测试，输出详细结果和统计报告
"""

import unittest
import sys
import os
import time
from datetime import datetime

# 将项目根目录添加到系统路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def run_all_tests():
    """
    自动发现并运行所有测试
    输出详细测试结果、通过率统计和测试报告
    """
    # 测试开始时间
    start_time = time.time()

    print("=" * 60)
    print("  童言稚语播放器 - 单元测试")
    print(f"  测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    print()

    # 创建测试加载器，自动发现 tests 目录下的所有测试
    loader = unittest.TestLoader()
    start_dir = os.path.dirname(__file__)
    suite = loader.discover(start_dir, pattern='test_*.py')

    # 统计测试总数
    total_tests = suite.countTestCases()
    print(f"[信息] 共发现 {total_tests} 个测试用例")
    print()

    # 运行测试（详细模式）
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # 计算耗时
    elapsed_time = time.time() - start_time

    print()
    print("=" * 60)
    print("  测试报告")
    print("=" * 60)

    # 输出通过率统计
    total = result.testsRun
    passed = total - len(result.failures) - len(result.errors)
    failed = len(result.failures)
    errors = len(result.errors)
    skipped = len(getattr(result, 'skipped', []))

    pass_rate = (passed / total * 100) if total > 0 else 0

    print(f"  总测试数: {total}")
    print(f"  通过: {passed}")
    print(f"  失败: {failed}")
    print(f"  错误: {errors}")
    if skipped:
        print(f"  跳过: {skipped}")
    print(f"  通过率: {pass_rate:.1f}%")
    print(f"  耗时: {elapsed_time:.2f} 秒")
    print()

    # 输出失败详情
    if result.failures:
        print("-" * 60)
        print("  失败详情:")
        print("-" * 60)
        for test, traceback in result.failures:
            print(f"  [失败] {test}")
            # 只显示最后几行错误信息
            lines = traceback.strip().split('\n')
            for line in lines[-3:]:
                print(f"    {line}")
            print()

    # 输出错误详情
    if result.errors:
        print("-" * 60)
        print("  错误详情:")
        print("-" * 60)
        for test, traceback in result.errors:
            print(f"  [错误] {test}")
            lines = traceback.strip().split('\n')
            for line in lines[-3:]:
                print(f"    {line}")
            print()

    # 最终结果
    print("=" * 60)
    if result.wasSuccessful():
        print("  结果: 全部通过!")
    else:
        print(f"  结果: 存在问题 ({failed} 失败, {errors} 错误)")
    print("=" * 60)

    # 返回退出码（0=成功, 1=失败）
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    exit_code = run_all_tests()
    sys.exit(exit_code)
