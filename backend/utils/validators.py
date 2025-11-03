def validate_property_data(data):
    errors = []
    if not data.get('title'):
        errors.append('Title is required')
    if not data.get('city'):
        errors.append('City is required')
    return errors
