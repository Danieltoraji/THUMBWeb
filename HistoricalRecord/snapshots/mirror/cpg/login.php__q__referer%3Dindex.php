<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html><head>
	<meta http-equiv="Content-Type" content="text/html; charset=gb2312" />
	<meta name="description" content="登入" />
	<meta name="keywords" content="PHP, MySQL, bulletin, board, free, open, source, smf, simple, machines, forum" />
	<script language="JavaScript" type="text/javascript" src="http://www.thumb.org.cn:8081/thumb/forum/Themes/default/script.js"></script>
	<script language="JavaScript" type="text/javascript"><!--
		var smf_theme_url = "http://www.thumb.org.cn:8081/thumb/forum/Themes/classic";
		var smf_images_url = "http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images";
	// --></script>
	<title>登入</title>
	<link rel="stylesheet" type="text/css" href="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/style.css" />
	<link rel="help" href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=help" target="_blank" />
	<link rel="search" href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=search" />
	<link rel="contents" href="http://www.thumb.org.cn:8081/thumb/forum/index.php" />
</head>
<body>
	<table cellspacing="0" cellpadding="0" border="0" align="center" width="95%" class="tborder">
		<tr style="background-color: #ffffff;">
			<td valign="middle" align="left"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/smflogo.gif" alt="" /></td>
			<td valign="middle">
				欢迎光临, <b>访客</b>. 请先 <a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=login">登入</a> 或 <a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=register">注册一个账号</a>.
				<br />十一月 29, 2006, 02:26:56 am
			</td>
		</tr>
		<tr class="windowbg2">
			<td colspan="2" valign="middle" align="center" class="tborder" style="border-width: 1px 0 0 0; font-size: smaller;">
				<a href="http://www.thumb.org.cn"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/thumbhome.gif" alt="THUMB首页" border="0" /></a> 
				<a href="http://www.thumb.org.cn:8081/thumb/cpg"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/album.gif" alt="THUMB相册" border="0" /></a> 
				<a href="http://www.thumb.org.cn:8081/thumb/forum/index.php"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/home.gif" alt="首页" border="0" /></a> 
				<a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=help" target="_blank"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/help.gif" alt="说明" border="0" /></a> 
				<a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=search"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/search.gif" alt="搜寻" border="0" /></a> 
				<a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=login"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/login.gif" alt="登入" border="0" /></a> 
				<a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=register"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/chinese-simplified/register.gif" alt="注册" border="0" /></a>
			</td>
		</tr>
		<tr class="windowbg2">
			<td colspan="2" height="24" class="tborder" style="border-width: 1px 0 0 0; padding-left: 1ex;">
				<b>公告:</b> THUMB网站开通，论坛开通！请大家把 <a href="http://www.thumb.org.cn" target="_blank">www.thumb.org.cn</a>加入收藏 <img src="http://www.thumb.org.cn:8081/thumb/forum/Smileys/classic/smiley.gif" alt="Smiley" border="0" />
			</td>
		</tr>
	</table>

	<br />
	<table cellspacing="0" cellpadding="10" border="0" align="center" width="95%" class="tborder">
		<tr><td valign="top" bgcolor="#ffffff">
		<form action="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=login2" name="frmLogin" method="post" style="margin-top: 4ex;">
			<table border="0" width="400" cellspacing="0" cellpadding="4" class="tborder" align="center">
				<tr class="titlebg">
					<td colspan="2">
						<img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/icons/login_sm.gif" alt="" align="top" /> 登入
					</td>
				</tr><tr class="windowbg">
					<td width="50%" align="right"><b>会员账号:</b></td>
					<td><input type="text" name="user" size="20" value="" /></td>
				</tr><tr class="windowbg">
					<td align="right"><b>密码:</b></td>
					<td><input type="password" name="passwrd" value="" size="20" /></td>
				</tr><tr class="windowbg">
					<td align="right"><b>登入时间 (分钟数):</b></td>
					<td><input type="text" name="cookielength" size="4" maxlength="4" value="60" /></td>
				</tr><tr class="windowbg">
					<td align="right"><b>永远自动登入:</b></td>
					<td><input type="checkbox" name="cookieneverexp" class="check" onclick="document.frmLogin.cookielength.disabled = this.checked;" /></td>
				</tr><tr class="windowbg">
					<td align="center" colspan="2"><input type="submit" value="登入" style="margin-top: 2ex;" /></td>
				</tr><tr class="windowbg">
					<td align="center" colspan="2" class="smalltext"><a href="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=reminder">忘了您的密码吗?</a><br /><br /></td>
				</tr>
			</table>
		</form>
		<script language="JavaScript" type="text/javascript"><!--
			document.frmLogin.user.focus();
		// --></script>
		</td></tr>
	</table>
	<table cellspacing="0" cellpadding="0" border="0" align="center" width="95%">
		<tr><td nowrap="nowrap" align="right">
			<form action="http://www.thumb.org.cn:8081/thumb/forum/index.php?action=login2" method="post"><br />
				<input type="text" name="user" size="7" />
				<input type="password" name="passwrd" size="7" />
				<select name="cookielength">
					<option value="60">一小时</option>
					<option value="1440">一天</option>
					<option value="10080">一周</option>
					<option value="302400">一个月</option>
					<option value="-1" selected="selected">永远</option>
				</select>
				<input type="submit" value="登入" /><br />
				请输入账号, 密码以及预计登入时间
			</form>
		</td></tr>
	</table>
	<br />

	<table cellspacing="0" cellpadding="3" border="0" align="center" width="95%" class="tborder">
		<tr style="background-color: #ffffff;">
			<td width="28%" valign="middle" align="right">
				<a href="http://www.mysql.com/" target="_blank"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/mysql.gif" alt="Powered by MySQL" width="88" height="31" border="0" /></a>
				<a href="http://www.php.net/" target="_blank"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/php.gif" alt="Powered by PHP" width="88" height="31" border="0" /></a>
			</td>
			<td width="44%" valign="middle" align="center">
				
		<span class="smalltext" style="display: inline; visibility: visible; font-family: Verdana, Arial, sans-serif;">THUMB队友论坛&copy; 2004, <a href="http://www.smf.cn" title="SMF 中文开发者社区——简单就好">smf.cn</a> &amp; <a href="http://www.fmben.com" title="踏趣网">fmben.com</a><!--<a href="http://www.lewismedia.com/">Lewis Media</a>-->. 版权所有.<br />  Powered by <a href="http://www.simplemachines.org/" target="_blank">SMF 1.0.3</a> <a href="http://www.lewismedia.com/" target="_blank">Lewis Media</a>.

		</span>
			</td>
			<td width="28%" valign="middle" align="left">
				<a href="http://validator.w3.org/check/referer" target="_blank"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/valid-xhtml10.gif" alt="Valid XHTML 1.0!" width="88" height="31" border="0" /></a>
				<a href="http://jigsaw.w3.org/css-validator/check/referer" target="_blank"><img src="http://www.thumb.org.cn:8081/thumb/forum/Themes/classic/images/valid-css.gif" alt="Valid CSS!" width="88" height="31" border="0" /></a>
			</td>
		</tr>
	</table>
</body>
</html>