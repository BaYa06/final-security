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
