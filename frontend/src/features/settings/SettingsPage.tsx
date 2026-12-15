import { useEffect, useState, type FormEvent } from "react";
import { apiRequest } from "@/api/client";
import { useAuth, type TotpSetupPayload } from "@/hooks/useAuth";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface CompanySettings {
  company_name: string;
  country: string;
  default_currency: string;
  timezone: string;
  gst_enabled: boolean;
  gstin: string;
  invoice_prefix: string;
}

export function SettingsPage() {
  const { user, initTotpSetup, confirmTotpSetup, disableTotp } = useAuth();
  const [settings, setSettings] = useState<CompanySettings | null>(null);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [totpSetup, setTotpSetup] = useState<TotpSetupPayload | null>(null);
  const [totpCode, setTotpCode] = useState("");
  const [disablePassword, setDisablePassword] = useState("");
  const [disableCode, setDisableCode] = useState("");
  const [totpMessage, setTotpMessage] = useState<string | null>(null);
  const [totpError, setTotpError] = useState<string | null>(null);
  const [totpBusy, setTotpBusy] = useState(false);

  useEffect(() => {
    apiRequest<CompanySettings>("/company/settings/")
      .then(setSettings)
      .catch((err: Error) => setError(err.message));
  }, []);

  async function handleSave(e: FormEvent) {
    e.preventDefault();
    if (!settings) return;
    setSaved(false);
    try {
      const updated = await apiRequest<CompanySettings>("/company/settings/", {
        method: "PATCH",
        body: JSON.stringify(settings),
      });
      setSettings(updated);
      setSaved(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save settings");
    }
  }

  async function handleStartTotpSetup() {
    setTotpError(null);
    setTotpMessage(null);
    setTotpBusy(true);
    try {
      const data = await initTotpSetup();
      setTotpSetup(data);
      setTotpCode("");
    } catch (err) {
      setTotpError(err instanceof Error ? err.message : "Failed to start 2FA setup");
    } finally {
      setTotpBusy(false);
    }
  }

  async function handleConfirmTotpSetup(e: FormEvent) {
    e.preventDefault();
    setTotpError(null);
    setTotpMessage(null);
    setTotpBusy(true);
    try {
      await confirmTotpSetup(totpCode);
      setTotpSetup(null);
      setTotpCode("");
      setTotpMessage("Two-factor authentication is now enabled.");
    } catch (err) {
      setTotpError(err instanceof Error ? err.message : "Invalid authenticator code");
    } finally {
      setTotpBusy(false);
    }
  }

  async function handleDisableTotp(e: FormEvent) {
    e.preventDefault();
    setTotpError(null);
    setTotpMessage(null);
    setTotpBusy(true);
    try {
      await disableTotp(disablePassword, disableCode);
      setDisablePassword("");
      setDisableCode("");
      setTotpMessage("Two-factor authentication has been disabled.");
    } catch (err) {
      setTotpError(err instanceof Error ? err.message : "Failed to disable 2FA");
    } finally {
      setTotpBusy(false);
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        breadcrumb="Settings"
        title="Settings & Administration"
        subtitle="Company profile, currency, timezone, GST, and invoice numbering"
      />

      {error && (
        <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs px-3 py-2 rounded-[4px]">
          {error}
        </div>
      )}
      {saved && (
        <div className="border border-[#BBF7D0] bg-[#DCFCE7] text-[#166534] text-xs px-3 py-2 rounded-[4px]">
          Company settings saved.
        </div>
      )}

      {!settings ? (
        <Card>
          <CardHeader>
            <Skeleton className="h-4 w-56" />
          </CardHeader>
          <CardContent className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {Array.from({ length: 6 }).map((_, idx) => (
              <div key={idx} className="space-y-1.5">
                <Skeleton className="h-3 w-24" />
                <Skeleton className="h-9 w-full" />
              </div>
            ))}
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <h2 className="text-[15px] font-semibold text-[#0F172A]">Company Profile &amp; Tax Configuration</h2>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSave} className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
              <div>
                <label className="block font-semibold text-[#0F172A] mb-1">Company Name</label>
                <Input
                  value={settings.company_name}
                  onChange={(e) => setSettings({ ...settings, company_name: e.target.value })}
                />
              </div>
              <div>
                <label className="block font-semibold text-[#0F172A] mb-1">Default Currency</label>
                <Input
                  value={settings.default_currency}
                  onChange={(e) => setSettings({ ...settings, default_currency: e.target.value })}
                />
              </div>
              <div>
                <label className="block font-semibold text-[#0F172A] mb-1">Timezone</label>
                <Input
                  value={settings.timezone}
                  onChange={(e) => setSettings({ ...settings, timezone: e.target.value })}
                />
              </div>
              <div>
                <label className="block font-semibold text-[#0F172A] mb-1">Country</label>
                <Input
                  value={settings.country}
                  onChange={(e) => setSettings({ ...settings, country: e.target.value })}
                />
              </div>
              <div>
                <label className="block font-semibold text-[#0F172A] mb-1">GSTIN</label>
                <Input
                  value={settings.gstin}
                  onChange={(e) => setSettings({ ...settings, gstin: e.target.value })}
                />
              </div>
              <div>
                <label className="block font-semibold text-[#0F172A] mb-1">Invoice Prefix</label>
                <Input
                  value={settings.invoice_prefix}
                  onChange={(e) => setSettings({ ...settings, invoice_prefix: e.target.value })}
                />
              </div>
              <div className="md:col-span-3 flex justify-end">
                <Button type="submit" variant="accent">Save Settings</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {user && (
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between gap-2">
              <h2 className="text-[15px] font-semibold text-[#0F172A]">
                Two-Factor Authentication (TOTP)
              </h2>
              <span
                className={`text-[11px] font-semibold px-2 py-0.5 rounded-[4px] ${
                  user.totp_enabled
                    ? "bg-[#DCFCE7] text-[#166534]"
                    : "bg-[#F1F5F9] text-[#475569]"
                }`}
              >
                {user.totp_enabled ? "Enabled" : "Not Enabled"}
              </span>
            </div>
          </CardHeader>
          <CardContent className="space-y-4 text-xs">
            {totpError && (
              <div role="alert" className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] px-3 py-2 rounded-[4px]">
                {totpError}
              </div>
            )}
            {totpMessage && (
              <div className="border border-[#BBF7D0] bg-[#DCFCE7] text-[#166534] px-3 py-2 rounded-[4px]">
                {totpMessage}
              </div>
            )}

            {user.totp_enabled ? (
              user.totp_required ? (
                <p className="text-[#475569]">
                  Two-factor authentication is active and mandatory for {user.role} accounts.
                </p>
              ) : (
                <form onSubmit={handleDisableTotp} className="grid grid-cols-1 md:grid-cols-3 gap-3 items-end">
                  <div>
                    <label className="block font-semibold text-[#0F172A] mb-1">Current Password</label>
                    <Input
                      type="password"
                      required
                      value={disablePassword}
                      onChange={(e) => setDisablePassword(e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block font-semibold text-[#0F172A] mb-1">Authenticator Code</label>
                    <Input
                      type="text"
                      inputMode="numeric"
                      maxLength={6}
                      required
                      placeholder="123456"
                      value={disableCode}
                      onChange={(e) => setDisableCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                    />
                  </div>
                  <div>
                    <Button type="submit" variant="outline" disabled={totpBusy}>
                      {totpBusy ? "Disabling..." : "Disable 2FA"}
                    </Button>
                  </div>
                </form>
              )
            ) : totpSetup ? (
              <div className="flex flex-col md:flex-row gap-6 items-start">
                <img
                  src={`data:image/svg+xml;utf8,${encodeURIComponent(totpSetup.qr_svg)}`}
                  alt="TOTP QR Code"
                  className="w-36 h-36 bg-[#FFFFFF] p-2 rounded-[4px] border border-[#E2E8F0]"
                />
                <form onSubmit={handleConfirmTotpSetup} className="flex-1 space-y-3">
                  <div>
                    <p className="font-semibold text-[#0F172A]">Scan QR code or enter key manually</p>
                    <code className="text-xs font-mono text-[#475569] select-all break-all">
                      {totpSetup.secret}
                    </code>
                  </div>
                  <div className="flex flex-wrap gap-2 items-end">
                    <div className="w-44">
                      <label className="block font-semibold text-[#0F172A] mb-1">6-Digit Code</label>
                      <Input
                        type="text"
                        inputMode="numeric"
                        maxLength={6}
                        required
                        placeholder="123456"
                        value={totpCode}
                        onChange={(e) => setTotpCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                      />
                    </div>
                    <Button type="submit" variant="accent" disabled={totpBusy || totpCode.length !== 6}>
                      {totpBusy ? "Verifying..." : "Verify & Enable"}
                    </Button>
                    <Button type="button" variant="outline" onClick={() => setTotpSetup(null)}>
                      Cancel
                    </Button>
                  </div>
                </form>
              </div>
            ) : (
              <div className="flex items-center justify-between gap-4">
                <p className="text-[#475569]">
                  Protect your account with a 6-digit code from Google Authenticator, Authy, or 1Password.
                </p>
                <Button type="button" variant="accent" onClick={handleStartTotpSetup} disabled={totpBusy}>
                  {totpBusy ? "Preparing..." : "Enable 2FA"}
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
