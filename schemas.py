POST_SCHEMA = {
    'type': 'object',
    'properties': {
        'id': {'type': 'integer'},
        'title': {'type': 'string'},
        'body': {'type': 'string'},
        'userId': {'type': 'integer'},
    },
    'required': ['id', 'title', 'body', 'userId'],
}


POSTS_LIST_SCHEMA = {
    'type': 'array',
    'items': POST_SCHEMA,
    'minItems': 1,
}