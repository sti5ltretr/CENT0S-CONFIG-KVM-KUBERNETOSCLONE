# CurrenTek workspace and Seedstick

This repository holds three separated tracks.

- **CurrenTek Genesis** research, artwork, and laser electrode templates: `docs/GENESIS-RESEARCH.md`, `projects/currentek-genesis/artwork/`, `projects/currentek-genesis/laser/`
- **Ice swarm** local index of the separated projects: `projects/ice-swarm/`
- **Seedstick** isolated owner-commanded seed: `docs/SEEDSTICK-GUIDE.md`

The Kimi Mac project is waiting for its files in `projects/kimi-mac/`. The iPhone notes stay outside the Genesis track. See `docs/SEPARATION.md`.

## Start the seed

```sh
python3 seedstick/pack.py
python3 seedstick/seedstick.py verify
python3 seedstick/seedstick.py grow
python3 seedstick/tests/test_seedstick.py
```

## Download boot media

```sh
sh seedstick/host/fetch-prerequisites.sh
```
