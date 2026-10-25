# 108 Clock

Analog clock simulator with non-standard time base:

- **36 hours** per day
- **108 minutes** per hour
- **108 seconds** per minute

The hour dial shows **18 hours** (like a 12-hour analog clock, but with 18).
Minute and second dials are 108 units each.

Custom time runs proportionally to local time:

```text
1 real second = 243/50 = 4.86 custom seconds
```

## Run

```bash
python3 clock.py
```

Requires Python 3 and tkinter (usually bundled).

## License

MIT
