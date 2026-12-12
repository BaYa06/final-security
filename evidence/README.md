# Evidence index (A)
Lab 192.168.128.0/24 (UTM Host-Only): attacker Kali 192.168.128.20 -> broker 192.168.128.10.
Synthetic accounts only. Delete captures and logs after grades are released (course rule).

| File | Stage | Shows |
|---|---|---|
| *_lab_connectivity.png | - | Kali eth1 192.168.128.20, ping to the broker |
| *_broker_port_bound_lab_only.txt | all | port 1883 listens only on 192.168.128.10 |
| *_baseline_nmap.txt, *_baseline_nmap_mqtt.txt | baseline | open 1883, anonymous MQTT login via nmap script |
| *_baseline_anon_sub.txt, *_baseline_sys.txt | baseline | anonymous read of all topics; $SYS leaks broker version and client count |
| *_baseline_kali_anon_sub_*.png | baseline | screenshots of the anonymous read and the OPEN command from Kali |
| *_baseline_capture.pcapng | baseline | full capture of the baseline audit |
| *_baseline_connect_no_credentials.txt, *_baseline_wireshark_connect_no_auth.png | baseline | CONNECT without username/password flags (Connect Flags 0x02) |
| *_baseline_valve_cmd_plaintext.txt, *_baseline_wireshark_valve_open.png, *_baseline_valve_open_log.png | baseline | outsider sends OPEN to the actuator in plain text; actuator executes it |
| *_baseline_flood_*.png | baseline | rate-capped flood 100-2000 msg/s, 45 s; numbers in results/flood.csv |
| *_auth_kali_anonymous_refused.png | auth | anonymous client refused (not authorised) |
| *_auth_capture.pcapng | auth | capture of brute-force and login |
| *_auth_bruteforce_found_and_misuse.png | auth | password guessed in 26 attempts, then used to close the valve and read sensors |
| *_auth_passwords_plaintext.txt, *_auth_wireshark_password_plaintext.png | auth | passwords (incl. the guessed one) visible in clear text without TLS |
| *_auth_connect_timing.txt, *_auth_wireshark_connect_timing.png | auth | ConnAck in ~10-17 ms: broker does not slow down failed logins |
| *_acl_anonymous_refused.txt | acl | anonymous client still refused |
| *_acl_bruteforce_still_works.txt | acl | weak password still guessable: ACL does not stop guessing |
| *_acl_broker_auth_failures.txt | acl | broker log of failed logins (brute-force trace) |
| *_acl_operator_read_allowed.txt | acl | operator keeps its legitimate read access |
| *_acl_sys_denied.txt | acl | $SYS no longer readable |
| *_acl_spoof_blocked.txt, *_acl_spoof_blocked.png | acl | spoofed sensor reading (99.9) is dropped |
| *_acl_operator_cmd_sent.txt, *_acl_valve_log_no_close.txt, *_acl_valve_log*.png | auth->acl | operator's CLOSE executed at 14:17:54 (auth); after the switch to acl (reconnect 14:21:55) only controller's OPEN arrives, operator's CLOSE at 14:31:36 is silently dropped |
| *_acl_containers.txt | acl | running containers at the acl stage |
| *_tls_nmap.txt | tls | 1883 closed, only 8883 (ssl/mqtt) open |
| *_tls_plain_1883_refused.txt, *_tls_plain_on_8883_fails.txt | tls | plain MQTT no longer possible on either port |
| *_tls_untrusted_cert_refused.txt, *_tls_untrusted_cert_alert.txt, *_tls_wireshark_unknown_ca_alert.png | tls | client without the lab CA aborts with TLS alert 48 (Unknown CA): protection against a fake broker |
| *_tls_cert_verification.txt | tls | openssl: verify code 19 with public CAs only, 0 (ok) with the lab CA; TLSv1.3 negotiated |
| *_tls_capture.pcapng, *_tls_protocol_hierarchy.txt, *_tls_no_plaintext.txt, *_tls_kali_no_plaintext.png | tls | capture contains only TLS, no MQTT layer; password found 0 times (vs 3 in the auth capture) |
| *_tls_stolen_password_still_reads.txt | tls | with the public CA cert and a stolen password the attacker can still read: TLS does not authenticate clients |
| *_tls_operator_cmd_sent.txt, *_tls_valve_log_no_close.txt | tls | operator's CLOSE over TLS (14:56:04) still dropped by the ACL |
| *_mtls_legit_operator_reads.txt | mtls | legitimate operator with its own certificate still reads |
| *_mtls_stolen_password_refused.txt | mtls | stolen password without a client certificate: connection lost (broker: peer did not return a certificate) |
| *_mtls_forged_cert_refused.txt | mtls | self-made certificate with CN=operator: refused (broker: certificate verify failed) |
| *_mtls_server_requests_client_cert.txt | mtls | broker accepts only client certificates issued by CN=P13 Lab CA |
| *_mtls_broker_rejections.txt | mtls | broker log with the reason for each rejected attempt from 192.168.128.20 |
| *_mtls_flood_compromised_device.txt, *_mtls_flood_delivered.txt, *_mtls_flood_*.png | mtls | stolen sensor-05 certificate: 90 007 msgs sent, 72 727 delivered in 40 s, broker CPU 8.71 % |
| *_limits_flood_compromised_device.txt, *_limits_flood_delivered.txt, *_limits_firewall_counters.txt, *_limits_flood_pkts_rule_ineffective.png | limits | packet-rate rule (300 pkt/s): 79 740 delivered, only 355 packets dropped; ineffective |
| *_limits_flood_bytes_*.txt, *_limits_firewall_bytes_counters.txt, *_limits_flood_bytes_rule_effective.png | limits | byte-rate rule (32 kB/s): 8 295 delivered (~9x fewer), CPU back to 0.52 % |
| *_limits_big_packet*.txt, *_limits_big_packet_*.png | limits | 2000-byte packet: broker disconnects the client (oversize packet) |
| *_limits_max_connections.txt, *_limits_max_connections_refused.png | limits | 14 of 25 extra connections accepted (20 - 6), 11 refused |
| *_limits_measurements.png | limits | normal measurements of the limits stage |
| 2026-12-12_baseline_spoof_accepted.txt | baseline | spoofed sensor reading (99.9) from an anonymous client is accepted and delivered to subscribers (re-run on the rebuilt broker) |
