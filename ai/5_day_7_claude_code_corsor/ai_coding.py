# Mode 1: Autocomplete (Cmd+Space)
def calculate_tax(income):
    # Cursor autocompletes the whole function based on context
    if income < 10000:
        return 0
    elif income < 30000:
        return 0.1 * income
    elif income < 100000:
        return 0.2 * income
    else:
        return 0.3 * income

print(calculate_tax(5000))
print(calculate_tax(20000))
print(calculate_tax(50000))
print(calculate_tax(100000))

# Mode 2: Inline Edit (Cmd+K)
def search(query):
    try:
        result = db.query(query)
        print(f"Search successful for query: {query}")
        return result
    except Exception as e:
        print(f"Error occurred during search with query '{query}': {e}")
        return None

