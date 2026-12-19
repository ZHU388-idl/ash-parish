"""Terrain-only smoke test. Never replace the playable world with an empty landscape."""
import kit
import land

if __name__=='__main__':
    kit.OUT=kit.ROOT/'cache'/'test-terrain'
    kit.OUT.mkdir(exist_ok=True,parents=True)
    land.init(write_maps=False)
    land.model()
    kit.dump(True)
