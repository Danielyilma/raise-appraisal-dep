from typing import Any

from pydantic import TypeAdapter
from sqlalchemy import TypeDecorator
from sqlalchemy.dialects.postgresql import JSONB


class PydanticSerializer(TypeDecorator):
    impl = JSONB
    cache_ok = True

    def __init__(self, schema, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.schema = schema
        self.adapter = TypeAdapter(self.schema)

    def process_bind_param(self, value, dialect):
        if value is None:
            return None  # Allow None values
        return self.adapter.dump_python(value, mode="json")

    def process_result_value(self, value, dialect):
        if value is None:
            return None  # Allow None values

        return self.adapter.validate_python(value)
