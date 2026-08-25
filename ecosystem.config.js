/**
 * Alpha Trading 305 - Enterprise PM2 Ecosystem Configuration for 24/5 VPS Hosting
 *
 * Usage:
 *   pm2 start ecosystem.config.js
 *   pm2 save
 *   pm2 startup
 */

module.exports = {
  apps: [
    {
      name: "alpha-305-api",
      script: "python",
      args: "-m uvicorn apps.api.main:app --host 0.0.0.0 --port 8000",
      cwd: "./",
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: "1G",
      env: {
        APP_ENV: "production",
        ZERO_TOKEN_QUANT_MODE: "true",
        ENABLE_LIVE_EXECUTION: "false",
      },
    },
    {
      name: "alpha-305-dashboard",
      script: "node_modules/next/dist/bin/next",
      args: "start -p 3000",
      cwd: "./apps/dashboard",
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: "1G",
      env: {
        NODE_ENV: "production",
        PORT: 3000,
      },
    },
    {
      name: "alpha-305-quant-daemon",
      script: "python",
      args: "scripts/run_quant_daemon.py",
      cwd: "./",
      instances: 1,
      autorestart: true,
      restart_delay: 5000,
      watch: false,
      max_memory_restart: "500M",
      env: {
        ZERO_TOKEN_QUANT_MODE: "true",
      },
    },
  ],
};
