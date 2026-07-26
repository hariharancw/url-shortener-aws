terraform {
  backend "s3" {
    bucket = "url-shortener-tfstate-hariharan"
    key    = "url-shortener/terraform.tfstate"
    region = "ap-south-1"
  }
}
