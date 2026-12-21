#!/usr/bin/env python3
"""The airdefenders route to its door's mutual-TLS listener.

ADR 1302 decision 2 (goatcore docs/design/validated-encryption-every-hop.md,
section 1 row 7). With the door on and airdefenders_oauth2_proxy_listener_mtls
on, the route addresses https://oauth2-proxy-airdefenders:4443 through a
serversTransport it defines itself, spiffe-oauth2-proxy-airdefenders, which
accepts only spiffe://<trust domain>/oauth2-proxy-airdefenders. Otherwise the
route is as before: the door's 4180, or the game itself with the door off.

Run: python3 ops/ansible/tests/test_airdefenders_route_listener_render.py
Needs: jinja2, pyyaml.
"""
from pathlib import Path
import unittest

import jinja2
import yaml

ANSIBLE = Path(__file__).resolve().parents[1]
TD = "zagros-b.zagros.example.org"
VALUES = {
    "site_id": "zagros-b", "site_dns_zone": "zagros.example.org",
    "airdefenders_traefik_dynamic_dir": "/etc/traefik/dynamic",
    "airdefenders_traefik_dynamic_filename": "airdefenders.yml",
    "airdefenders_traefik_cert_resolver": "le",
    "airdefenders_url_host": "airdefenders." + TD,
    "airdefenders_traefik_mesh_only_middleware": "mesh-only-allowlist@file",
    "airdefenders_container_port": 8095,
}


def ansible_bool(v):
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("1", "true", "yes", "on", "y", "t")


def http(enabled, listener, **extra):
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(str(ANSIBLE)), undefined=jinja2.StrictUndefined)
    env.filters["bool"] = ansible_bool
    values = dict(VALUES, airdefenders_oauth2_proxy_enabled=enabled,
                  airdefenders_oauth2_proxy_listener_mtls=listener, **extra)
    return yaml.safe_load(env.get_template("templates/airdefenders-traefik-dynamic.yml.j2").render(**values))["http"]


class Route(unittest.TestCase):
    def test_listener_on_addresses_4443_through_its_own_transport(self):
        h = http(True, True)
        lb = h["services"]["airdefenders"]["loadBalancer"]
        self.assertEqual(lb["servers"], [{"url": "https://oauth2-proxy-airdefenders:4443"}])
        self.assertEqual(lb["serversTransport"], "spiffe-oauth2-proxy-airdefenders")
        self.assertEqual(h["serversTransports"], {"spiffe-oauth2-proxy-airdefenders": {
            "spiffe": {"ids": ["spiffe://%s/oauth2-proxy-airdefenders" % TD]}}})

    def test_the_trust_domain_follows_spire_trust_domain(self):
        h = http(True, True, spire_trust_domain="td.zagros.example.org")
        self.assertEqual(h["serversTransports"]["spiffe-oauth2-proxy-airdefenders"]["spiffe"]["ids"],
                         ["spiffe://td.zagros.example.org/oauth2-proxy-airdefenders"])

    def test_listener_off_keeps_the_door_on_4180(self):
        h = http(True, False)
        lb = h["services"]["airdefenders"]["loadBalancer"]
        self.assertEqual(lb["servers"], [{"url": "http://oauth2-proxy-airdefenders:4180"}])
        self.assertNotIn("serversTransport", lb)
        self.assertNotIn("serversTransports", h)

    def test_door_off_addresses_the_game_whatever_the_listener_switch(self):
        for listener in (False, True):
            with self.subTest(listener=listener):
                h = http(False, listener)
                lb = h["services"]["airdefenders"]["loadBalancer"]
                self.assertEqual(lb["servers"], [{"url": "http://airdefenders:8095"}])
                self.assertNotIn("serversTransport", lb)
                self.assertNotIn("serversTransports", h)

    def test_the_router_is_unchanged_by_the_listener_switch(self):
        self.assertEqual(http(True, True)["routers"], http(True, False)["routers"])


class Play(unittest.TestCase):
    def setUp(self):
        play = yaml.safe_load((ANSIBLE / "airdefenders.yml").read_text())
        self.tasks = {t.get("name"): t for t in play[0]["tasks"]}
        self.order = [t.get("name") for t in play[0]["tasks"]]

    def test_refuses_without_traefik_svid_or_door_4443_before_the_route_is_written(self):
        t = self.tasks["Refuse to route to a 4443 the door or Traefik cannot serve"]
        self.assertEqual(t["ansible.builtin.assert"]["that"], [
            "traefik_backend_mtls | default(false) | bool",
            "'OAUTH2_PROXY_HTTPS_ADDRESS=0.0.0.0:4443' in airdefenders_door_env.stdout_lines",
        ])
        self.assertLess(self.order.index("Refuse to route to a 4443 the door or Traefik cannot serve"),
                        self.order.index("Write Traefik dynamic config (file provider)"))

    def test_reads_the_door_only_with_both_switches_on(self):
        t = self.tasks["Read whether the door serves the mutual-TLS listener"]
        self.assertIn("airdefenders_oauth2_proxy_enabled | bool", t["when"])
        self.assertIn("airdefenders_oauth2_proxy_listener_mtls | bool", t["when"])


if __name__ == "__main__":
    unittest.main()
