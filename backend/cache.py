from flask_caching import Cache

# app.py me init hoga, routes me import karke use karenge
cache = Cache()


# jab bhi trek ya booking change ho, purana cache hata do
# warna user ko purana data dikhega (jaise slots galat)
def clear_trek_cache():
    cache.delete("open_treks")
    cache.delete("all_treks")
    cache.delete("admin_stats")
