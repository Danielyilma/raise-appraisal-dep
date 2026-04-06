from sqlalchemy.orm import registry

from app.persistence.sqlalchemy import map_registry

def map_models(mapper_registry: registry):

    return map_registry