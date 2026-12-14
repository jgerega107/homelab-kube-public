"""Select hardware acceleration before Jellyfin opens its durable configuration."""

import json
import os
import ssl
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

GPU_LABEL = "intel.feature.node.kubernetes.io/gpu"


def has_intel_gpu(node: str) -> bool:
    credentials = Path("/var/run/secrets/kubernetes.io/serviceaccount")
    request = Request(
        "https://kubernetes.default.svc/api/v1/nodes/" + quote(node, safe=""),
        headers={
            "Authorization": "Bearer " + (credentials / "token").read_text().strip()
        },
    )
    context = ssl.create_default_context(cafile=str(credentials / "ca.crt"))
    # API/RBAC failures must fail initialization, not masquerade as missing hardware.
    with urlopen(request, context=context, timeout=15) as response:
        node_info = json.load(response)
    return node_info.get("metadata", {}).get("labels", {}).get(GPU_LABEL) == "true"


def configure(intel_gpu: bool, path: Path) -> None:
    mode = "qsv" if intel_gpu else "none"

    # Invalid existing XML must fail startup, rather than overwrite settings.
    tree = (
        ET.parse(path)
        if path.exists()
        else ET.ElementTree(ET.Element("EncodingOptions"))
    )
    root = tree.getroot()
    if root is None:
        raise ValueError("Encoding configuration has no root element")
    if root.tag != "EncodingOptions":
        raise ValueError(f"Unexpected encoding configuration root: {root.tag}")

    def set_option(name: str, value: str) -> None:
        element = root.find(name)
        if element is None:
            element = ET.SubElement(root, name)
        element.text = value

    set_option("HardwareAccelerationType", mode)
    set_option("EnableHardwareEncoding", "true" if intel_gpu else "false")
    set_option("TranscodingTempPath", "/config/data/transcodes")
    if intel_gpu and not root.findtext("QsvDevice"):
        set_option("QsvDevice", "/dev/dri/renderD128")

    # Keep codec, tone-mapping, quality, and other saved options across moves.
    # Replace atomically so interruption cannot leave a partially written XML file.
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            tree.write(handle, encoding="utf-8", xml_declaration=True)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f"NFD Intel GPU={intel_gpu}; hardware acceleration={mode}", flush=True)


if __name__ == "__main__":
    configure(
        has_intel_gpu(os.environ["NODE_NAME"]), Path("/config/config/encoding.xml")
    )
