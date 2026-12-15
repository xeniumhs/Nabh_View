import cdsapi

try:
    client = cdsapi.Client()
    print("CDS API client initialized successfully!")
except Exception as e:
    print("CDS API initialization failed:")
    print(e)
    