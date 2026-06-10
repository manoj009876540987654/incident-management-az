alertName: MySQLStopped
service: mysql

SOP Solution:
1) Verify MySQL service status:
   sudo systemctl status mysql --no-pager
2) Review recent MySQL logs:
   sudo journalctl -u mysql -n 100 --no-pager
3) Restart MySQL:
   sudo systemctl restart mysql
4) Verify service is active:
   sudo systemctl is-active mysql

SOP Command:
commandId: mysql_restart_then_verify_1
template: sudo systemctl restart mysql && sudo systemctl is-active mysql

Why:
Restart is the first corrective step after confirming the service is stopped; verification ensures MySQL is actually back.