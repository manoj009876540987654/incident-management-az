alertName: ApacheStopped
service: apache

SOP Solution:
1) Verify Apache service status:
   sudo systemctl status apache2 --no-pager
2) Validate Apache configuration:
   sudo apache2ctl configtest
3) Restart Apache:
   sudo systemctl restart apache2
4) Verify service is active:
   sudo systemctl is-active apache2

SOP Command:
commandId: apache_configtest_then_restart_1
template: sudo apache2ctl configtest && sudo systemctl restart apache2

Why:
We run config test before restart to avoid restarting with a broken configuration.