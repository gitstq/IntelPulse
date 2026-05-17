"""
IntelPulse DNS Query Command
IntelPulse DNS查询命令

Performs DNS record lookups using system DNS resolvers.
Supports A, AAAA, MX, NS, TXT, CNAME, and SOA record types.
"""

import socket
from intelpulse.commands.base import BaseCommand


class DNSCommand(BaseCommand):
    """DNS record query using system resolvers."""

    SUPPORTED_TYPES = ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"]

    def execute(self, domain: str, record_type: str = "A"):
        """
        Query DNS records for a domain.

        Args:
            domain: Domain name (e.g., example.com)
            record_type: DNS record type (A, AAAA, MX, NS, TXT, CNAME, SOA)

        Returns:
            dict: Formatted DNS query results
        """
        domain = domain.strip().lower().removesuffix(".")
        record_type = record_type.upper()

        if record_type not in self.SUPPORTED_TYPES:
            return {
                "title": f"🔗 DNS Query: {domain}",
                "error": f"Unsupported record type: {record_type}",
                "hint": f"Supported types: {', '.join(self.SUPPORTED_TYPES)}",
            }

        cache_key = self.config.get_cache_key("dns", domain, record_type)

        cached = self._get_cached(cache_key)
        if cached:
            cached["cached"] = True
            return cached

        try:
            rows = []

            if record_type == "A":
                results = self._query_a(domain)
                for ip in results:
                    rows.append([domain, "A", ip, "IPv4 Address"])

            elif record_type == "AAAA":
                results = self._query_aaaa(domain)
                for ip in results:
                    rows.append([domain, "AAAA", ip, "IPv6 Address"])

            elif record_type == "MX":
                results = self._query_mx(domain)
                for priority, exchange in results:
                    rows.append([domain, "MX", f"{exchange} (priority: {priority})", "Mail Exchange"])

            elif record_type == "NS":
                results = self._query_ns(domain)
                for ns in results:
                    rows.append([domain, "NS", ns, "Name Server"])

            elif record_type == "TXT":
                results = self._query_txt(domain)
                for txt in results:
                    rows.append([domain, "TXT", txt[:60] + ("..." if len(txt) > 60 else ""), "Text Record"])

            elif record_type == "CNAME":
                results = self._query_cname(domain)
                for target in results:
                    rows.append([domain, "CNAME", target, "Canonical Name"])

            elif record_type == "SOA":
                results = self._query_soa(domain)
                for key, value in results.items():
                    rows.append([domain, "SOA", f"{key}: {value}", "Start of Authority"])

            if not rows:
                rows.append([domain, record_type, "No records found", ""])

            result = {
                "title": f"🔗 DNS Query: {domain} ({record_type})",
                "columns": ["Domain", "Type", "Value", "Description"],
                "rows": rows,
                "count": len(rows),
            }

            self._set_cached(cache_key, result)
            return result

        except Exception as e:
            return {
                "title": f"🔗 DNS Query: {domain} ({record_type})",
                "error": f"DNS query failed: {e}",
                "hint": "Check the domain name and ensure DNS resolution is available.",
            }

    def _query_a(self, domain):
        """Query A records (IPv4)."""
        try:
            results = socket.getaddrinfo(domain, None, socket.AF_INET)
            return list(set(r[4][0] for r in results))
        except socket.gaierror:
            return []

    def _query_aaaa(self, domain):
        """Query AAAA records (IPv6)."""
        try:
            results = socket.getaddrinfo(domain, None, socket.AF_INET6)
            return list(set(r[4][0] for r in results))
        except socket.gaierror:
            return []

    def _query_mx(self, domain):
        """Query MX records using DNS resolver library."""
        try:
            # Use a manual DNS query approach via UDP
            import struct

            # Build DNS query packet
            transaction_id = b'\x12\x34'
            flags = b'\x01\x00'  # Standard query, recursion desired
            qdcount = b'\x00\x01'
            ancount = b'\x00\x00'
            nscount = b'\x00\x00'
            arcount = b'\x00\x00'

            # Build question section
            question = b''
            for label in domain.split('.'):
                question += bytes([len(label)]) + label.encode()
            question += b'\x00'  # Root label
            question += b'\x00\x0f'  # MX type
            question += b'\x00\x01'  # IN class

            packet = transaction_id + flags + qdcount + ancount + nscount + arcount + question

            # Send query to Google DNS
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            sock.sendto(packet, ("8.8.8.8", 53))

            response, _ = sock.recvfrom(4096)
            sock.close()

            # Parse response (simplified MX extraction)
            return self._parse_mx_response(response, domain)

        except Exception:
            return []

    def _parse_mx_response(self, response, domain):
        """Parse MX records from DNS response."""
        results = []
        try:
            # Skip header (12 bytes) and question section
            offset = 12
            # Skip question
            while response[offset] != 0:
                offset += response[offset] + 1
            offset += 5  # null byte + type (2) + class (2)

            # Parse answers
            answer_count = struct.unpack('!H', response[6:8])[0]
            for _ in range(answer_count):
                if offset >= len(response):
                    break

                # Skip name pointer
                if response[offset] & 0xC0 == 0xC0:
                    offset += 2
                else:
                    while response[offset] != 0:
                        offset += response[offset] + 1
                    offset += 1

                if offset + 10 > len(response):
                    break

                rtype = struct.unpack('!H', response[offset:offset + 2])[0]
                rdlength = struct.unpack('!H', response[offset + 8:offset + 10])[0]
                offset += 10

                if rtype == 15 and rdlength > 2:  # MX record
                    preference = struct.unpack('!H', response[offset:offset + 2])[0]
                    # Parse exchange name
                    name_offset = offset + 2
                    exchange = self._parse_dns_name(response, name_offset)
                    if exchange:
                        results.append((preference, exchange))

                offset += rdlength

            results.sort(key=lambda x: x[0])
        except Exception:
            pass

        return results

    def _parse_dns_name(self, data, offset):
        """Parse a DNS name from response data."""
        labels = []
        seen = set()
        original_offset = offset

        while offset < len(data):
            if data[offset] == 0:
                break
            if data[offset] & 0xC0 == 0xC0:
                # Pointer
                if offset in seen:
                    break
                seen.add(offset)
                pointer = struct.unpack('!H', data[offset:offset + 2])[0] & 0x3FFF
                offset = pointer
                continue

            length = data[offset]
            offset += 1
            if offset + length <= len(data):
                labels.append(data[offset:offset + length].decode('ascii', errors='replace'))
                offset += length

        return '.'.join(labels) if labels else None

    def _query_ns(self, domain):
        """Query NS records."""
        try:
            import struct

            transaction_id = b'\x23\x45'
            flags = b'\x01\x00'
            qdcount = b'\x00\x01'
            ancount = b'\x00\x00'
            nscount = b'\x00\x00'
            arcount = b'\x00\x00'

            question = b''
            for label in domain.split('.'):
                question += bytes([len(label)]) + label.encode()
            question += b'\x00\x00\x02\x00\x01'  # NS type, IN class

            packet = transaction_id + flags + qdcount + ancount + nscount + arcount + question

            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            sock.sendto(packet, ("8.8.8.8", 53))

            response, _ = sock.recvfrom(4096)
            sock.close()

            return self._parse_ns_response(response)

        except Exception:
            return []

    def _parse_ns_response(self, response):
        """Parse NS records from DNS response."""
        results = []
        try:
            import struct
            offset = 12

            # Skip question
            while response[offset] != 0:
                offset += response[offset] + 1
            offset += 5

            answer_count = struct.unpack('!H', response[6:8])[0]
            for _ in range(answer_count):
                if offset >= len(response):
                    break

                if response[offset] & 0xC0 == 0xC0:
                    offset += 2
                else:
                    while response[offset] != 0:
                        offset += response[offset] + 1
                    offset += 1

                if offset + 10 > len(response):
                    break

                rtype = struct.unpack('!H', response[offset:offset + 2])[0]
                rdlength = struct.unpack('!H', response[offset + 8:offset + 10])[0]
                offset += 10

                if rtype == 2:  # NS record
                    ns_name = self._parse_dns_name(response, offset)
                    if ns_name:
                        results.append(ns_name)

                offset += rdlength

        except Exception:
            pass

        return results

    def _query_txt(self, domain):
        """Query TXT records."""
        try:
            import struct

            transaction_id = b'\x34\x56'
            flags = b'\x01\x00'
            qdcount = b'\x00\x01'
            ancount = b'\x00\x00'
            nscount = b'\x00\x00'
            arcount = b'\x00\x00'

            question = b''
            for label in domain.split('.'):
                question += bytes([len(label)]) + label.encode()
            question += b'\x00\x00\x10\x00\x01'  # TXT type, IN class

            packet = transaction_id + flags + qdcount + ancount + nscount + arcount + question

            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            sock.sendto(packet, ("8.8.8.8", 53))

            response, _ = sock.recvfrom(4096)
            sock.close()

            return self._parse_txt_response(response)

        except Exception:
            return []

    def _parse_txt_response(self, response):
        """Parse TXT records from DNS response."""
        results = []
        try:
            import struct
            offset = 12

            while response[offset] != 0:
                offset += response[offset] + 1
            offset += 5

            answer_count = struct.unpack('!H', response[6:8])[0]
            for _ in range(answer_count):
                if offset >= len(response):
                    break

                if response[offset] & 0xC0 == 0xC0:
                    offset += 2
                else:
                    while response[offset] != 0:
                        offset += response[offset] + 1
                    offset += 1

                if offset + 10 > len(response):
                    break

                rtype = struct.unpack('!H', response[offset:offset + 2])[0]
                rdlength = struct.unpack('!H', response[offset + 8:offset + 10])[0]
                offset += 10

                if rtype == 16:  # TXT record
                    txt_start = offset
                    txt_len = response[offset]
                    txt_data = response[offset + 1:offset + 1 + txt_len]
                    results.append(txt_data.decode('utf-8', errors='replace'))

                offset += rdlength

        except Exception:
            pass

        return results

    def _query_cname(self, domain):
        """Query CNAME records."""
        try:
            import struct

            transaction_id = b'\x45\x67'
            flags = b'\x01\x00'
            qdcount = b'\x00\x01'
            ancount = b'\x00\x00'
            nscount = b'\x00\x00'
            arcount = b'\x00\x00'

            question = b''
            for label in domain.split('.'):
                question += bytes([len(label)]) + label.encode()
            question += b'\x00\x00\x05\x00\x01'  # CNAME type, IN class

            packet = transaction_id + flags + qdcount + ancount + nscount + arcount + question

            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            sock.sendto(packet, ("8.8.8.8", 53))

            response, _ = sock.recvfrom(4096)
            sock.close()

            return self._parse_cname_response(response)

        except Exception:
            return []

    def _parse_cname_response(self, response):
        """Parse CNAME records from DNS response."""
        results = []
        try:
            import struct
            offset = 12

            while response[offset] != 0:
                offset += response[offset] + 1
            offset += 5

            answer_count = struct.unpack('!H', response[6:8])[0]
            for _ in range(answer_count):
                if offset >= len(response):
                    break

                if response[offset] & 0xC0 == 0xC0:
                    offset += 2
                else:
                    while response[offset] != 0:
                        offset += response[offset] + 1
                    offset += 1

                if offset + 10 > len(response):
                    break

                rtype = struct.unpack('!H', response[offset:offset + 2])[0]
                rdlength = struct.unpack('!H', response[offset + 8:offset + 10])[0]
                offset += 10

                if rtype == 5:  # CNAME record
                    cname = self._parse_dns_name(response, offset)
                    if cname:
                        results.append(cname)

                offset += rdlength

        except Exception:
            pass

        return results

    def _query_soa(self, domain):
        """Query SOA records."""
        try:
            import struct

            transaction_id = b'\x56\x78'
            flags = b'\x01\x00'
            qdcount = b'\x00\x01'
            ancount = b'\x00\x00'
            nscount = b'\x00\x00'
            arcount = b'\x00\x00'

            question = b''
            for label in domain.split('.'):
                question += bytes([len(label)]) + label.encode()
            question += b'\x00\x00\x06\x00\x01'  # SOA type, IN class

            packet = transaction_id + flags + qdcount + ancount + nscount + arcount + question

            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(self.config.timeout)
            sock.sendto(packet, ("8.8.8.8", 53))

            response, _ = sock.recvfrom(4096)
            sock.close()

            return self._parse_soa_response(response)

        except Exception:
            return {}

    def _parse_soa_response(self, response):
        """Parse SOA records from DNS response."""
        result = {}
        try:
            import struct
            offset = 12

            while response[offset] != 0:
                offset += response[offset] + 1
            offset += 5

            answer_count = struct.unpack('!H', response[6:8])[0]
            for _ in range(answer_count):
                if offset >= len(response):
                    break

                if response[offset] & 0xC0 == 0xC0:
                    offset += 2
                else:
                    while response[offset] != 0:
                        offset += response[offset] + 1
                    offset += 1

                if offset + 10 > len(response):
                    break

                rtype = struct.unpack('!H', response[offset:offset + 2])[0]
                rdlength = struct.unpack('!H', response[offset + 8:offset + 10])[0]
                offset += 10

                if rtype == 6:  # SOA record
                    mname = self._parse_dns_name(response, offset)
                    # Skip past mname
                    name_offset = offset
                    while response[name_offset] != 0:
                        if response[name_offset] & 0xC0 == 0xC0:
                            name_offset += 2
                            break
                        name_offset += response[name_offset] + 1
                    else:
                        name_offset += 1

                    rname = self._parse_dns_name(response, name_offset)

                    # Skip past rname
                    rname_offset = name_offset
                    while response[rname_offset] != 0:
                        if response[rname_offset] & 0xC0 == 0xC0:
                            rname_offset += 2
                            break
                        rname_offset += response[rname_offset] + 1
                    else:
                        rname_offset += 1

                    serial_data = response[rname_offset:rname_offset + 20]
                    if len(serial_data) >= 20:
                        serial, refresh, retry, expire, minimum = struct.unpack('!IIIII', serial_data)
                        result = {
                            "Primary NS": mname or "N/A",
                            "Responsible": rname or "N/A",
                            "Serial": str(serial),
                            "Refresh": str(refresh) + "s",
                            "Retry": str(retry) + "s",
                            "Expire": str(expire) + "s",
                            "Minimum TTL": str(minimum) + "s",
                        }

                offset += rdlength

        except Exception:
            pass

        return result
