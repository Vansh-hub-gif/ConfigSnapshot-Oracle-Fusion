def _pick(item, *keys, default=None):
    for key in keys:
        if key in item and item[key] is not None:
            return item[key]
    return default


def _bool(value):
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, str):
        if value.upper() in ("Y", "YES", "TRUE", "1"):
            return True
        if value.upper() in ("N", "NO", "FALSE", "0"):
            return False
    return value


def map_subinventories(subinventories):
    mapped = []
    for item in subinventories:
        mapped.append({
            "organizationCode": _pick(item, "organizationCode", "OrganizationCode"),
            "organizationName": _pick(item, "organizationName", "OrganizationName"),
            "subinventoryCode": _pick(item, "subinventoryCode", "SubinventoryCode", "SecondaryInventoryName"),
            "description": _pick(item, "description", "Description"),
            "locatorControlType": _pick(item, "locatorControlType", "LocatorControlType", "LocatorType", "LocatorTypeMeaning"),
            "assetType": _pick(item, "assetType", "AssetType", "AssetInventory", "AssetInventoryFlag"),
            "reservable": _bool(_pick(item, "reservable", "Reservable", "ReservableFlag")),
            "nettable": _bool(_pick(item, "nettable", "Nettable", "NettableFlag")),
            "includeInATP": _bool(_pick(item, "includeInATP", "IncludeInATP", "IncludeInAtp", "IncludeInATPFlag")),
            "defaultMaterialStatus": _pick(item, "defaultMaterialStatus", "DefaultMaterialStatus", "MaterialStatusCode", "MaterialStatus"),
            "trackableAsLPN": _bool(_pick(item, "trackableAsLPN", "TrackableAsLPN", "LPNControl")),
            "disableDate": _pick(item, "disableDate", "DisableDate"),
        })
    return mapped


def map_locators(locators):
    mapped = []
    for item in locators:
        segments = item.get("locatorSegments") or {}
        locator_value = _pick(item, "locatorValue", "LocatorValue", "Locator", "LocatorName")
        parts = str(locator_value).split(".") if locator_value else []
        mapped.append({
            "organizationCode": _pick(item, "organizationCode", "OrganizationCode", "_parentOrganizationCode"),
            "subinventoryCode": _pick(item, "subinventoryCode", "SubinventoryCode", "SecondaryInventoryName", "_parentSubinventoryCode"),
            "locatorValue": locator_value,
            "aisle": _pick(segments, "aisle", "Aisle", default=parts[0] if len(parts) > 0 else None),
            "row": _pick(segments, "row", "Row", default=parts[1] if len(parts) > 1 else None),
            "bin": _pick(segments, "bin", "Bin", default=parts[2] if len(parts) > 2 else None),
            "description": _pick(item, "description", "Description"),
            "locatorType": _pick(item, "locatorType", "LocatorType", "InventoryLocationTypeMeaning"),
            "materialStatus": _pick(item, "materialStatus", "MaterialStatus", "MaterialStatusCode"),
            "pickingSequence": _pick(item, "pickingSequence", "PickingSequence"),
            "enabled": _bool(_pick(item, "enabled", "Enabled", "EnabledFlag", default=True)),
            "disableDate": _pick(item, "disableDate", "DisableDate"),
        })
    return mapped
