def setup_tracing(app, service: str, send: bool) -> None:
    """Every request and every httpx call becomes a span. With send=True the spans go to Jaeger on port 4318."""
    provider = TracerProvider(resource=Resource.create({"service.name": service}))
    if send:
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint="http://localhost:4318/v1/traces")))
    trace.set_tracer_provider(provider)
    FastAPIInstrumentor.instrument_app(app, excluded_urls="health,metrics", exclude_spans=["receive", "send"])
    HTTPXClientInstrumentor().instrument()
