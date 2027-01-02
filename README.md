# CurrenTek workspace and Agent OS

CurrenTek and Agent OS are different projects. This repository holds the separated tracks.

- **CurrenTek Genesis** research, artwork, and laser electrode templates: `docs/GENESIS-RESEARCH.md`, `projects/currentek-genesis/artwork/`, `projects/currentek-genesis/laser/`
- **Ice swarm** local index of the separated projects: `projects/ice-swarm/`
- **Agent OS** starter seed, currently named Seedstick: `docs/SEEDSTICK-GUIDE.md`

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
