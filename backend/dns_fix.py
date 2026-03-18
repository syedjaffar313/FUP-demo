# ============================================================
# DNS Override — fixes corporate DNS resolving Azure AD to
# internal IPs that block outbound connections.
# This monkey-patches socket.getaddrinfo for specific hosts.
# ============================================================

import socket
import logging

logger = logging.getLogger(__name__)

# Map of hostnames that need DNS override → their real public IPs
_DNS_OVERRIDES = {
    "login.microsoftonline.com": "20.190.177.85",
    "login.microsoft.com": "20.190.177.85",
    "login.mso.msidentity.com": "20.190.177.85",
}

_original_getaddrinfo = socket.getaddrinfo


def _patched_getaddrinfo(host, port, *args, **kwargs):
    """Override DNS resolution for specific Azure AD hosts."""
    if isinstance(host, str) and host.lower() in _DNS_OVERRIDES:
        override_ip = _DNS_OVERRIDES[host.lower()]
        logger.debug("DNS override: %s → %s", host, override_ip)
        # Return the overridden IP in the same format as getaddrinfo
        return _original_getaddrinfo(override_ip, port, *args, **kwargs)
    return _original_getaddrinfo(host, port, *args, **kwargs)


def check_and_apply():
    """Check if Azure AD DNS is broken and apply override if needed."""
    try:
        results = _original_getaddrinfo("login.microsoftonline.com", 443)
        ip = results[0][4][0]
        # Check if it resolves to a private/internal IP
        if ip.startswith("6.") or ip.startswith("10.") or ip.startswith("172.") or ip.startswith("192.168."):
            logger.warning(
                "Azure AD DNS resolves to internal IP %s — applying DNS override to %s",
                ip, _DNS_OVERRIDES.get("login.microsoftonline.com")
            )
            socket.getaddrinfo = _patched_getaddrinfo
            return True
        else:
            logger.info("Azure AD DNS OK: %s", ip)
            return False
    except Exception as e:
        logger.warning("DNS check failed (%s), applying override as precaution", e)
        socket.getaddrinfo = _patched_getaddrinfo
        return True
