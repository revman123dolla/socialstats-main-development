FROM hcr.house.gov/base-images/nginx:stable

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Install runtime dependencies in one layer
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    supervisor \
    unixodbc \
    curl \
    && pip3 install --no-cache-dir cryptography \
    && curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add - \
    && curl https://packages.microsoft.com/config/ubuntu/22.04/prod.list > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql17 mssql-tools \
    && apt-get clean && rm -rf /var/lib/apt/lists/* /root/.cache/pip /tmp/* /var/tmp/*

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Copy application code
COPY /src/ /app/src/

# Ensure correct permissions for flask_session directory
RUN mkdir -p /app/src/flask_session && chown -R www-data:www-data /app/src/flask_session

# Copy Nginx and Supervisor configurations
COPY conf/nginx.conf /etc/nginx/nginx.conf
COPY conf/default /etc/nginx/sites-available/default
COPY conf/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

ENV PYTHONUNBUFFERED=True
ENV PYTHONIOENCODING=UTF-8

RUN ln -sf /dev/stdout /var/log/nginx/access.log \
  && ln -sf /dev/stderr /var/log/nginx/error.log

# RUN mkdir -p /app/logs && chown www-data:www-data /app/logs

ENV HOST=0.0.0.0
ENV PORT=5000

EXPOSE 5000



CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
