"""Issue one short-lived room token on a trusted host only."""

import argparse
import os
from datetime import timedelta
from uuid import uuid4

from livekit import api


def issue_token(room: str, name: str) -> str:
    if not room.strip() or not name.strip():
        raise ValueError("Room and participant name are required")
    return (
        api.AccessToken(os.environ["LIVEKIT_API_KEY"], os.environ["LIVEKIT_API_SECRET"])
        .with_identity(str(uuid4()))
        .with_name(name)
        .with_grants(
            api.VideoGrants(
                room_join=True,
                room=room,
                can_publish=True,
                can_subscribe=True,
                can_publish_data=False,
                can_update_own_metadata=False,
            )
        )
        .with_ttl(timedelta(minutes=15))
        .to_jwt()
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("room")
    parser.add_argument("name")
    args = parser.parse_args()
    try:
        print(issue_token(args.room, args.name))
    except (KeyError, ValueError) as error:
        parser.error(str(error))
