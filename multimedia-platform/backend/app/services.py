from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import Protocol
from urllib.parse import quote

from azure.cosmos import CosmosClient, PartitionKey
from azure.identity import DefaultAzureCredential
from azure.core.exceptions import ResourceExistsError
from azure.storage.blob import BlobServiceClient


class MetadataRepository(Protocol):
    def list_assets(self) -> list[dict]: ...
    def get_asset(self, asset_id: str) -> dict | None: ...
    def create_asset(self, asset: dict) -> dict: ...
    def update_asset(self, asset_id: str, fields: dict) -> dict | None: ...
    def delete_asset(self, asset_id: str) -> dict | None: ...


class BlobStorage(Protocol):
    def upload_asset(self, asset_id: str, file_name: str, content: bytes, content_type: str) -> dict: ...
    def delete_asset(self, blob_name: str | None) -> None: ...


@dataclass
class InMemoryMetadataRepository:
    assets: dict[str, dict]

    def list_assets(self) -> list[dict]:
        return sorted(self.assets.values(), key=lambda item: item["created_at"], reverse=True)

    def get_asset(self, asset_id: str) -> dict | None:
        return self.assets.get(asset_id)

    def create_asset(self, asset: dict) -> dict:
        self.assets[asset["id"]] = asset
        return asset

    def update_asset(self, asset_id: str, fields: dict) -> dict | None:
        asset = self.assets.get(asset_id)
        if not asset:
            return None
        asset.update(fields)
        return asset

    def delete_asset(self, asset_id: str) -> dict | None:
        return self.assets.pop(asset_id, None)


class CosmosMetadataRepository:
    def __init__(self, config):
        credential = DefaultAzureCredential(exclude_interactive_browser_credential=False)
        if config["COSMOS_KEY"]:
            client = CosmosClient(config["COSMOS_ENDPOINT"], credential=config["COSMOS_KEY"])
        else:
            client = CosmosClient(config["COSMOS_ENDPOINT"], credential=credential)

        database = client.create_database_if_not_exists(id=config["COSMOS_DATABASE_NAME"])
        self.container = database.create_container_if_not_exists(
            id=config["COSMOS_CONTAINER_NAME"],
            partition_key=PartitionKey(path="/media_type"),
        )

    def list_assets(self) -> list[dict]:
        return list(self.container.query_items("SELECT * FROM c ORDER BY c.created_at DESC", enable_cross_partition_query=True))

    def get_asset(self, asset_id: str) -> dict | None:
        items = list(self.container.query_items(
            query="SELECT * FROM c WHERE c.id = @id",
            parameters=[{"name": "@id", "value": asset_id}],
            enable_cross_partition_query=True,
        ))
        return items[0] if items else None

    def create_asset(self, asset: dict) -> dict:
        self.container.create_item(asset)
        return asset

    def update_asset(self, asset_id: str, fields: dict) -> dict | None:
        asset = self.get_asset(asset_id)
        if not asset:
            return None
        asset.update(fields)
        self.container.replace_item(item=asset["id"], body=asset)
        return asset

    def delete_asset(self, asset_id: str) -> dict | None:
        asset = self.get_asset(asset_id)
        if not asset:
            return None
        self.container.delete_item(item=asset_id, partition_key=asset["media_type"])
        return asset


class InMemoryBlobStorage:
    def __init__(self):
        self.files: dict[str, dict] = {}

    def upload_asset(self, asset_id: str, file_name: str, content: bytes, content_type: str) -> dict:
        blob_name = f"{asset_id}/{quote(file_name)}"
        self.files[blob_name] = {"content": content, "content_type": content_type}
        return {
            "blob_name": blob_name,
            "blob_url": f"https://example.local/{blob_name}",
            "content_type": content_type,
        }

    def delete_asset(self, blob_name: str | None) -> None:
        if blob_name:
            self.files.pop(blob_name, None)


class AzureBlobStorage:
    def __init__(self, config):
        if config["AZURE_STORAGE_CONNECTION_STRING"]:
            service_client = BlobServiceClient.from_connection_string(config["AZURE_STORAGE_CONNECTION_STRING"])
        else:
            account_url = f"https://{config['AZURE_STORAGE_ACCOUNT_NAME']}.blob.core.windows.net"
            service_client = BlobServiceClient(account_url=account_url, credential=DefaultAzureCredential(exclude_interactive_browser_credential=False))
        self.container_name = config["AZURE_STORAGE_CONTAINER_NAME"]
        self.container_client = service_client.get_container_client(self.container_name)
        try:
            self.container_client.create_container()
        except ResourceExistsError:
            pass

    def upload_asset(self, asset_id: str, file_name: str, content: bytes, content_type: str) -> dict:
        blob_name = f"{asset_id}/{quote(file_name)}"
        blob_client = self.container_client.get_blob_client(blob_name)
        blob_client.upload_blob(BytesIO(content), overwrite=True, content_type=content_type)
        return {
            "blob_name": blob_name,
            "blob_url": blob_client.url,
            "content_type": content_type,
        }

    def delete_asset(self, blob_name: str | None) -> None:
        if blob_name:
            self.container_client.delete_blob(blob_name, delete_snapshots="include")


def build_metadata_repository(config) -> MetadataRepository:
    if config["USE_IN_MEMORY_SERVICES"] or not config["COSMOS_ENDPOINT"]:
        return InMemoryMetadataRepository({})
    return CosmosMetadataRepository(config)


def build_blob_storage(config) -> BlobStorage:
    if config["USE_IN_MEMORY_SERVICES"] or (
        not config["AZURE_STORAGE_CONNECTION_STRING"] and not config["AZURE_STORAGE_ACCOUNT_NAME"]
    ):
        return InMemoryBlobStorage()
    return AzureBlobStorage(config)
