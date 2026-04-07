from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class PublishedEvent:
    topic: str
    key: str
    value: Dict[str, Any]


@dataclass
class MockKafkaPublisher:
    events: List[PublishedEvent] = field(default_factory=list)

    def publish(self, topic: str, key: str, value: Dict[str, Any]) -> None:
        self.events.append(PublishedEvent(topic=topic, key=key, value=value))
