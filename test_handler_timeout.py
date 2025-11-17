#!/usr/bin/env python3
"""
Test script to demonstrate handler timeout functionality.

This script tests that:
1. Handlers that complete within timeout are successful
2. Handlers that exceed timeout raise TimeoutError
3. Consumer continues processing after timeout
"""

import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError


def fast_handler():
    """Handler that completes quickly."""
    print("Fast handler: Starting...")
    time.sleep(2)
    print("Fast handler: Completed!")
    return "success"


def slow_handler():
    """Handler that exceeds timeout."""
    print("Slow handler: Starting...")
    time.sleep(20)  # This will be interrupted
    print("Slow handler: Completed!")  # This won't be reached
    return "success"


def test_fast_handler():
    """Test that fast handler completes successfully."""
    print("\n" + "="*60)
    print("TEST 1: Fast handler (2 seconds) with 15 second timeout")
    print("="*60)

    executor = ThreadPoolExecutor(max_workers=1)
    try:
        future = executor.submit(fast_handler)
        result = future.result(timeout=15)
        print(f"✅ SUCCESS: Handler completed with result: {result}")
        return True
    except FutureTimeoutError as e:
        print(f"❌ FAILED: Handler timed out unexpectedly")
        return False
    finally:
        executor.shutdown(wait=False)


def test_slow_handler():
    """Test that slow handler times out."""
    print("\n" + "="*60)
    print("TEST 2: Slow handler (20 seconds) with 15 second timeout")
    print("="*60)

    executor = ThreadPoolExecutor(max_workers=1)
    try:
        future = executor.submit(slow_handler)
        result = future.result(timeout=15)
        print(f"❌ FAILED: Handler should have timed out but completed with: {result}")
        return False
    except FutureTimeoutError as e:
        print(f"✅ SUCCESS: Handler timed out as expected after 15 seconds")
        return True
    finally:
        executor.shutdown(wait=False)


def test_multiple_messages():
    """Test that consumer can continue after timeout."""
    print("\n" + "="*60)
    print("TEST 3: Multiple messages with mixed fast/slow handlers")
    print("="*60)

    messages = [
        ("Message 1", 2, True),   # Fast - should succeed
        ("Message 2", 20, False), # Slow - should timeout
        ("Message 3", 3, True),   # Fast - should succeed
        ("Message 4", 25, False), # Slow - should timeout
        ("Message 5", 1, True),   # Fast - should succeed
    ]

    executor = ThreadPoolExecutor(max_workers=1)
    results = []

    try:
        for msg_name, sleep_time, should_succeed in messages:
            print(f"\nProcessing {msg_name} (sleep={sleep_time}s)...")

            try:
                future = executor.submit(time.sleep, sleep_time)
                future.result(timeout=15)
                print(f"  {msg_name}: Completed")

                if should_succeed:
                    print(f"  ✅ {msg_name}: Success (as expected)")
                    results.append(True)
                else:
                    print(f"  ❌ {msg_name}: Should have timed out!")
                    results.append(False)

            except FutureTimeoutError as e:
                if not should_succeed:
                    print(f"  ✅ {msg_name}: Timed out (as expected)")
                    results.append(True)
                else:
                    print(f"  ❌ {msg_name}: Should not have timed out!")
                    results.append(False)

        success_count = sum(results)
        total_count = len(results)
        print(f"\n{'='*60}")
        print(f"Results: {success_count}/{total_count} tests passed")
        print(f"{'='*60}")

        return all(results)
    finally:
        executor.shutdown(wait=False)


if __name__ == "__main__":
    print("Handler Timeout Test Suite")
    print("="*60)
    
    test1_passed = test_fast_handler()
    test2_passed = test_slow_handler()
    test3_passed = test_multiple_messages()
    
    print("\n" + "="*60)
    print("FINAL RESULTS")
    print("="*60)
    print(f"Test 1 (Fast handler): {'✅ PASSED' if test1_passed else '❌ FAILED'}")
    print(f"Test 2 (Slow handler): {'✅ PASSED' if test2_passed else '❌ FAILED'}")
    print(f"Test 3 (Multiple messages): {'✅ PASSED' if test3_passed else '❌ FAILED'}")
    
    all_passed = test1_passed and test2_passed and test3_passed
    print(f"\nOverall: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
    print("="*60)

