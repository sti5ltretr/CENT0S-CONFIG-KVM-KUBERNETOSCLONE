#!/usr/bin/env python3
import os

print("hello from skill", os.environ.get("SEEDSTICK_SKILL", "hello"))
