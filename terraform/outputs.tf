output "api_url" {
  value       = aws_apigatewayv2_api.http_api.api_endpoint
  description = "Your API Gateway URL — copy this into index.html"
}

output "s3_website_url" {
  value       = aws_s3_bucket_website_configuration.frontend.website_endpoint
  description = "Your frontend website URL — open this in browser"
}
