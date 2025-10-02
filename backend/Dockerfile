# Create necessary directories
RUN mkdir -p /app/uploads /app/logs

# Set proper permissions
RUN chmod 755 /app/uploads /app/logs

# Create a non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1


