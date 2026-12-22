
AUTH_EMAIL_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="color-scheme" content="light">
    <meta name="supported-color-schemes" content="light">
    <title>Your Secret Santa Verification Code</title>
</head>

<body style="margin:0; padding:0; background-color:#f5f3ef; font-family:Arial, Helvetica, sans-serif; color:#292929;">

    <table role="presentation" width="100%" cellspacing="0" cellpadding="0"
        style="background-color:#f5f3ef; padding:40px 16px;">
        <tr>
            <td align="center">

                <table role="presentation" width="100%" cellspacing="0" cellpadding="0"
                    style="max-width:520px; background-color:#ffffff; border-radius:16px; overflow:hidden;">

                    <!-- Header -->
                    <tr>
                        <td align="center"
                            style="background-color:#174c38; padding:32px 24px;">

                            <p style="margin:0 0 12px; font-size:28px;">
                                &#127876;
                            </p>

                            <h1 style="margin:0; color:#ffffff; font-size:25px; font-weight:700; letter-spacing:0.5px;">
                                Secret Santa
                            </h1>

                            <p style="margin:10px 0 0; color:#d5e9dc; font-size:13px;">
                                A little magic is happening.
                            </p>
                        </td>
                    </tr>

                    <!-- Main Content -->
                    <tr>
                        <td style="padding:36px 32px 24px;">

                            <h2 style="margin:0 0 16px; font-size:22px; color:#242424;">
                                Hey {{ name }}!
                            </h2>

                            <p style="margin:0 0 16px; font-size:15px; line-height:1.7; color:#555555;">
                                Vinam here!
                            </p>

                            <p style="margin:0 0 24px; font-size:15px; line-height:1.7; color:#555555;">
                                Before you get to the fun part, let's make sure it's
                                actually you trying to get in. Here's your verification
                                code:
                            </p>

                            <!-- OTP Box -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0">
                                <tr>
                                    <td align="center"
                                        style="background-color:#f3f7f3; border:1px dashed #8baa96; border-radius:12px; padding:24px 12px;">

                                        <p style="margin:0 0 12px; font-size:11px; font-weight:700; letter-spacing:2px; color:#668071; text-transform:uppercase;">
                                            Your One-Time Password
                                        </p>

                                        <p style="margin:0; font-size:34px; font-weight:700; letter-spacing:10px; color:#174c38;">
                                            {{ otp }}
                                        </p>
                                    </td>
                                </tr>
                            </table>

                            <p style="margin:24px 0 12px; font-size:14px; line-height:1.6; color:#555555;">
                                This code will expire in
                                <strong style="color:#174c38;">5 minutes</strong>,
                                so don't leave it hanging around.
                            </p>

                            <p style="margin:0 0 24px; font-size:14px; line-height:1.6; color:#555555;">
                                Didn't request this? Just ignore this email.
                                Someone might have entered the wrong address.
                            </p>

                            <!-- Security Notice -->
                            <table role="presentation" width="100%" cellspacing="0" cellpadding="0">
                                <tr>
                                    <td style="background-color:#fff8eb; border-left:3px solid #e5ad4b; padding:14px 16px;">

                                        <p style="margin:0; font-size:13px; line-height:1.6; color:#775b28;">
                                            <strong>Quick security reminder:</strong>
                                            Don't share this code with anyone.
                                            Not even someone claiming to be from the
                                            Secret Santa team.
                                        </p>

                                    </td>
                                </tr>
                            </table>

                        </td>
                    </tr>

                    <!-- Footer -->
                    <tr>
                        <td align="center"
                            style="padding:24px 32px 30px; border-top:1px solid #eeeeee;">

                            <p style="margin:0 0 8px; font-size:14px; color:#444444;">
                                Happy gifting!
                            </p>

                            <p style="margin:0; font-size:13px; font-weight:700; color:#174c38;">
                                Vinam
                            </p>

                            <p style="margin:16px 0 0; font-size:11px; color:#999999; line-height:1.5;">
                                This is an automated email from the Secret Santa
                                application. Please don't reply to this email.
                                Even if you do reply, I'll just read it and ahh what else am i supposed to do about it.
                            </p>

                        </td>
                    </tr>

                </table>

                <p style="margin:20px 0 0; font-size:11px; color:#aaa9a5;">
                    Made with a little Christmas spirit.
                </p>

            </td>
        </tr>
    </table>

</body>
</html>
"""
