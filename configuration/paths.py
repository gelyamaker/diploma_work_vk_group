from pathlib import Path


# configuration/paths.py -> .parents[0] это configuration/,
# configuration/paths.py -> .parents[1] это diploma_work_vk_group/
PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]

TEST_DATA_PATH: Path = PROJECT_ROOT / "test_data.json"
TEST_CONFIG_PATH: Path = PROJECT_ROOT / "test_config.ini"

FILES_DIR: Path = PROJECT_ROOT / "files"
VIDEO_STORY_PATH: Path = FILES_DIR / "video_story.mp4"
