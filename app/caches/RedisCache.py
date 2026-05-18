import json
import redis


class RedisCache:
    def __init__(self):
        self.client = redis.Redis(
            host="host.docker.internal",
            port=6376,
            decode_responses=True
        )

    def get(self, key: str):
        data = self.client.get(key)

        if data:
            return json.loads(data)

        return None

    def set(self, key: str, value: dict, ttl=3600):
        self.client.setex(
            key,
            ttl,
            json.dumps(value)
        )