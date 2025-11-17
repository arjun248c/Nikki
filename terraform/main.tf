terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable APIs
resource "google_project_service" "apis" {
  for_each = toset([
    "aiplatform.googleapis.com",
    "bigquery.googleapis.com",
    "storage.googleapis.com",
    "container.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
    "secretmanager.googleapis.com",
    "cloudkms.googleapis.com"
  ])
  
  project = var.project_id
  service = each.value
}

# VPC Network
resource "google_compute_network" "security_vpc" {
  name                    = "security-bot-vpc"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "security_subnet" {
  name          = "security-bot-subnet"
  ip_cidr_range = "10.0.0.0/24"
  region        = var.region
  network       = google_compute_network.security_vpc.id
}

# GKE Cluster for bot deployment
resource "google_container_cluster" "security_cluster" {
  name     = "security-bot-cluster"
  location = var.region
  network  = google_compute_network.security_vpc.name
  subnetwork = google_compute_subnetwork.security_subnet.name

  remove_default_node_pool = true
  initial_node_count       = 1

  workload_identity_config {
    workload_pool = "${var.project_id}.svc.id.goog"
  }
}

resource "google_container_node_pool" "security_nodes" {
  name       = "security-node-pool"
  location   = var.region
  cluster    = google_container_cluster.security_cluster.name
  node_count = 2

  node_config {
    machine_type = "e2-standard-4"
    oauth_scopes = [
      "https://www.googleapis.com/auth/cloud-platform"
    ]
  }
}

# BigQuery for security data
resource "google_bigquery_dataset" "security_data" {
  dataset_id = "security_analytics"
  location   = "US"
}

resource "google_bigquery_table" "scan_results" {
  dataset_id = google_bigquery_dataset.security_data.dataset_id
  table_id   = "scan_results"

  schema = jsonencode([
    {
      name = "timestamp"
      type = "TIMESTAMP"
      mode = "REQUIRED"
    },
    {
      name = "target"
      type = "STRING"
      mode = "REQUIRED"
    },
    {
      name = "scan_type"
      type = "STRING"
      mode = "REQUIRED"
    },
    {
      name = "results"
      type = "JSON"
      mode = "NULLABLE"
    }
  ])
}

# Cloud Storage for tools and results
resource "google_storage_bucket" "security_tools" {
  name     = "${var.project_id}-security-tools"
  location = "US"
}

# Service Account for security bot
resource "google_service_account" "security_bot_sa" {
  account_id   = "security-bot"
  display_name = "Security Bot Service Account"
}

resource "google_project_iam_member" "security_bot_roles" {
  for_each = toset([
    "roles/aiplatform.user",
    "roles/bigquery.dataEditor",
    "roles/storage.objectAdmin",
    "roles/logging.logWriter",
    "roles/monitoring.metricWriter",
    "roles/secretmanager.secretAccessor",
    "roles/cloudkms.cryptoKeyEncrypterDecrypter"
  ])
  
  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.security_bot_sa.email}"
}

# Secret Manager for API keys
resource "google_secret_manager_secret" "api_keys" {
  secret_id = "security-bot-api-keys"
  
  replication {
    automatic = true
  }
}

# Cloud KMS for encryption
resource "google_kms_key_ring" "security_ring" {
  name     = "security-bot-ring"
  location = "global"
}

resource "google_kms_crypto_key" "security_key" {
  name     = "security-bot-key"
  key_ring = google_kms_key_ring.security_ring.id
}