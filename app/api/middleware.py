import time 
from infraestructure.monitoring.metrics import REQUEST_COUNT, REQUEST_LATENCY

async def metrics_middleware(request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    REQUEST_COUNT.inc()
    REQUEST_LATENCY.observe(duration)

    return response


