# Deployment Guide for Railway

This guide walks you through deploying the AI Comparison Aggregator platform on Railway.

## Prerequisites

1. Railway account (https://railway.app)
2. GitHub repository with this code
3. OpenAI API key

## Step 1: Prepare Your Repository

1. Push this code to a GitHub repository
2. Ensure all files are committed

## Step 2: Create Railway Project

1. Go to https://railway.app/new
2. Click "Deploy from GitHub repo"
3. Select your repository
4. Railway will detect the Dockerfile automatically

## Step 3: Add PostgreSQL Database

1. In your Railway project, click "+ New"
2. Select "Database" → "PostgreSQL"
3. Railway will provision a PostgreSQL instance
4. The `DATABASE_URL` will be automatically set in your service

## Step 4: Add Redis

1. Click "+ New" again
2. Select "Database" → "Redis"
3. The `REDIS_URL` will be automatically set

## Step 5: Configure Environment Variables

Go to your service settings and add these environment variables:

```
OPENAI_API_KEY=your-openai-api-key-here
SECRET_KEY=your-random-secret-key-here
ENVIRONMENT=production
ALLOWED_ORIGINS=https://your-railway-domain.railway.app
```

To generate a secure SECRET_KEY, run:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Step 6: Deploy

1. Railway will automatically deploy when you push to your main branch
2. Check the deployment logs for any errors
3. Once deployed, Railway will provide you with a public URL

## Step 7: Initialize Database

After first deployment, you may need to run migrations:

1. Go to your service in Railway
2. Click on "Settings" → "Deployments"
3. Find the active deployment
4. The database tables will be created automatically on first startup

## Step 8: Test Your Deployment

1. Visit your Railway URL
2. Check `/health` endpoint to verify the API is running
3. Try accessing `/` to see the API info
4. Test the frontend at the root URL

## Environment Variables Reference

Required variables:
- `DATABASE_URL` - Automatically set by Railway PostgreSQL
- `REDIS_URL` - Automatically set by Railway Redis
- `OPENAI_API_KEY` - Your OpenAI API key
- `SECRET_KEY` - Random secret for JWT signing

Optional variables:
- `PORT` - Automatically set by Railway (default: 8000)
- `ENVIRONMENT` - Set to "production"
- `ALLOWED_ORIGINS` - Comma-separated list of allowed CORS origins
- `MAX_CONCURRENT_REQUESTS` - Max scraping requests (default: 10)
- `MODEL_UPDATE_INTERVAL` - Seconds between model updates (default: 86400)

## Monitoring

1. Railway provides built-in logging and metrics
2. Access logs from the Railway dashboard
3. Set up alerts in Railway settings

## Scaling

Railway automatically scales based on demand:
- Vertical scaling happens automatically
- For horizontal scaling, configure in Railway settings

## Continuous Deployment

Railway automatically deploys when you push to your main branch:
1. Make changes locally
2. Commit and push to GitHub
3. Railway will automatically build and deploy

## Troubleshooting

### Database Connection Errors
- Verify `DATABASE_URL` is set correctly
- Check PostgreSQL service is running
- Review connection logs

### Missing Dependencies
- Ensure `requirements.txt` is up to date
- Check Dockerfile builds successfully locally

### API Errors
- Check environment variables are set
- Review application logs in Railway dashboard
- Verify OpenAI API key is valid

### Frontend Not Loading
- Check CORS settings in `ALLOWED_ORIGINS`
- Verify frontend build completed successfully
- Check nginx configuration

## Custom Domain

To use a custom domain:
1. Go to your service settings in Railway
2. Click "Settings" → "Domains"
3. Add your custom domain
4. Update DNS records as instructed
5. Update `ALLOWED_ORIGINS` to include your domain

## Backup and Recovery

Railway provides automatic backups for PostgreSQL:
1. Go to your PostgreSQL service
2. Click "Backups"
3. Configure backup schedule
4. Restore from backups if needed

## Cost Optimization

1. Use Railway's free tier for development
2. Monitor resource usage in dashboard
3. Scale down during low-traffic periods
4. Use caching to reduce API calls

## Security Best Practices

1. Never commit `.env` files
2. Rotate `SECRET_KEY` regularly
3. Keep dependencies updated
4. Monitor security advisories
5. Use HTTPS only (Railway provides this automatically)
6. Implement rate limiting for API endpoints
7. Regular security audits

## Support

For issues with:
- Railway: https://railway.app/help
- Application: Check logs and error messages
- OpenAI API: https://help.openai.com
