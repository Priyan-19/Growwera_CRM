import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowLeft,
  ArrowRight,
  Check,
  Copy,
  Eye,
  EyeOff,
  KeyRound,
  Lock,
  Mail,
  ShieldCheck,
} from "lucide-react";
import { AnimatePresence, motion } from "framer-motion";
import { useAuth, type TotpSetupPayload } from "@/hooks/useAuth";
import { ApiError } from "@/api/client";

type LoginPhase = "credentials" | "totp_verify" | "totp_setup";

export function LoginPage() {
  const { login, verifyTotpLogin, initTotpSetup, confirmTotpSetup } = useAuth();
  const navigate = useNavigate();
  const [phase, setPhase] = useState<LoginPhase>("credentials");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [challengeToken, setChallengeToken] = useState("");
  const [totpCode, setTotpCode] = useState("");
  const [setupData, setSetupData] = useState<TotpSetupPayload | null>(null);
  const [copiedSecret, setCopiedSecret] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const result = await login(email, password);
      if (result.status === "authenticated") {
        navigate("/", { replace: true });
        return;
      }
      setChallengeToken(result.challenge_token);
      setTotpCode("");
      if (result.status === "totp_setup_required") {
        const setup = await initTotpSetup(result.challenge_token);
        setSetupData(setup);
        setPhase("totp_setup");
      } else {
        setPhase("totp_verify");
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleTotpSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (phase === "totp_setup") {
        await confirmTotpSetup(totpCode, challengeToken);
      } else {
        await verifyTotpLogin(challengeToken, totpCode);
      }
      navigate("/", { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Invalid authenticator code.");
    } finally {
      setSubmitting(false);
    }
  }

  async function handleCopySecret() {
    if (!setupData?.secret) return;
    await navigator.clipboard?.writeText(setupData.secret).catch(() => null);
    setCopiedSecret(true);
    window.setTimeout(() => setCopiedSecret(false), 2000);
  }

  function resetToCredentials() {
    setPhase("credentials");
    setChallengeToken("");
    setTotpCode("");
    setSetupData(null);
    setCopiedSecret(false);
    setError(null);
  }

  return (
    <main className="relative min-h-screen bg-[#F8FAFC] flex items-center justify-center p-4 sm:p-6 lg:p-10 overflow-hidden">
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 opacity-45"
        style={{
          backgroundImage: "radial-gradient(#CBD5E1 1px, transparent 1px)",
          backgroundSize: "24px 24px",
        }}
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -top-40 left-1/2 -translate-x-1/2 w-[720px] h-[360px] rounded-full bg-[radial-gradient(ellipse_at_center,rgba(247,181,0,0.08)_0%,transparent_70%)]"
      />
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.28, ease: [0.16, 1, 0.3, 1] }}
        className="relative w-full max-w-[960px] lg:min-h-[520px] bg-[#FFFFFF] border border-[#E2E8F0] rounded-[16px] overflow-hidden grid grid-cols-1 lg:grid-cols-12 shadow-[0_20px_50px_rgba(15,23,42,0.09)]"
      >
        {/* Left Brand Panel */}
        <section className="relative lg:col-span-5 bg-[#0F172A] text-[#FFFFFF] p-8 sm:p-10 flex flex-col items-center justify-center text-center gap-2 overflow-hidden">
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-0 opacity-[0.06]"
            style={{
              backgroundImage: "radial-gradient(#FFFFFF 1px, transparent 1px)",
              backgroundSize: "20px 20px",
            }}
          />
          <div
            aria-hidden="true"
            className="pointer-events-none absolute inset-4 rounded-[12px] border border-[#1E293B]"
          />

          <motion.img
            src="/growera_logo.png"
            alt="Growwera"
            initial={{ opacity: 0, y: 14, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ duration: 0.45, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
            className="relative h-16 w-auto object-contain"
          />

          <motion.h1
            initial={{ opacity: 0, y: 16, letterSpacing: "0.06em" }}
            animate={{ opacity: 1, y: 0, letterSpacing: "-0.02em" }}
            transition={{ duration: 0.55, delay: 0.25, ease: [0.16, 1, 0.3, 1] }}
            className="relative font-headline text-4xl sm:text-[42px] leading-tight font-extrabold text-[#E2E8F0]"
          >
            Agency CRM
          </motion.h1>
        </section>

        {/* Right Sign-In & 2FA Panel */}
        <section className="relative lg:col-span-7 p-6 sm:p-10 lg:p-12 flex flex-col justify-center bg-[#FFFFFF]">
          <div
            aria-hidden="true"
            className="hidden lg:block absolute top-0 left-0 right-0 h-1 bg-[#F7B500]"
          />
          <AnimatePresence mode="wait">
            <motion.div
              key={phase}
              initial={{ opacity: 0, x: 8 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -8 }}
              transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
              className="w-full max-w-md mx-auto flex flex-col gap-6"
            >
              <div className="space-y-1.5">
                <h2 className="font-headline text-2xl font-bold tracking-tight text-[#0F172A]">
                  {phase === "credentials" && "Sign in to your account"}
                  {phase === "totp_verify" && "Two-factor authentication"}
                  {phase === "totp_setup" && "Set up authenticator app"}
                </h2>
                <p className="text-[13px] text-[#475569] leading-relaxed">
                  {phase === "credentials" &&
                    "Enter your work email and password to continue."}
                  {phase === "totp_verify" &&
                    "Enter the 6-digit code from your authenticator app."}
                  {phase === "totp_setup" &&
                    "Scan the QR code with Google Authenticator or Authy, then enter the 6-digit code below."}
                </p>
              </div>

              {error && (
                <div
                  role="alert"
                  className="border border-[#B91C1C]/30 bg-[#FEE2E2] text-[#991B1B] text-xs font-medium px-3.5 py-2.5 rounded-[8px]"
                >
                  {error}
                </div>
              )}

              {phase === "credentials" ? (
                <form onSubmit={handleSubmit} className="flex flex-col gap-4">
                  <div className="flex flex-col gap-1.5">
                    <label htmlFor="login-email" className="text-xs font-semibold text-[#0F172A]">
                      Work Email
                    </label>
                    <div className="relative flex items-center">
                      <Mail className="w-4 h-4 text-[#64748B] absolute left-3.5 pointer-events-none" aria-hidden="true" />
                      <input
                        id="login-email"
                        name="email"
                        type="email"
                        required
                        autoComplete="email"
                        placeholder="name@company.in"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        className="w-full h-11 pl-10 pr-3.5 rounded-[8px] border border-[#E2E8F0] bg-[#FFFFFF] text-base sm:text-sm text-[#0F172A] placeholder:text-[#64748B] hover:border-[#CBD5E1] focus:outline-none focus:border-[#0F172A] focus:ring-2 focus:ring-[#0F172A]/10 transition-all"
                      />
                    </div>
                  </div>

                  <div className="flex flex-col gap-1.5">
                    <label htmlFor="login-password" className="text-xs font-semibold text-[#0F172A]">
                      Password
                    </label>
                    <div className="relative flex items-center">
                      <Lock className="w-4 h-4 text-[#64748B] absolute left-3.5 pointer-events-none" aria-hidden="true" />
                      <input
                        id="login-password"
                        name="password"
                        type={showPassword ? "text" : "password"}
                        required
                        autoComplete="current-password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        className="w-full h-11 pl-10 pr-11 rounded-[8px] border border-[#E2E8F0] bg-[#FFFFFF] text-base sm:text-sm text-[#0F172A] hover:border-[#CBD5E1] focus:outline-none focus:border-[#0F172A] focus:ring-2 focus:ring-[#0F172A]/10 transition-all"
                      />
                      <button
                        type="button"
                        aria-label="Toggle visibility"
                        onClick={() => setShowPassword((v) => !v)}
                        className="absolute right-3 text-[#64748B] hover:text-[#0F172A] p-1 rounded-[4px] cursor-pointer transition-colors"
                      >
                        {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                      </button>
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={submitting}
                    className="mt-2 w-full h-11 inline-flex items-center justify-center gap-2 px-4 rounded-[8px] bg-[#0F172A] hover:bg-[#1E293B] text-[#FFFFFF] text-sm font-semibold shadow-xs cursor-pointer active:scale-[0.99] disabled:opacity-60 transition-all"
                  >
                    <span>{submitting ? "Signing in..." : "Sign in"}</span>
                    <ArrowRight className="w-4 h-4" aria-hidden="true" />
                  </button>
                </form>
              ) : (
                <form onSubmit={handleTotpSubmit} className="flex flex-col gap-4">
                  {phase === "totp_setup" && setupData && (
                    <div className="flex flex-col sm:flex-row items-center gap-4 p-4 rounded-[10px] border border-[#E2E8F0] bg-[#F8FAFC]">
                      <div className="p-2 bg-[#FFFFFF] rounded-[8px] border border-[#E2E8F0] shadow-xs shrink-0">
                        <img
                          src={`data:image/svg+xml;utf8,${encodeURIComponent(setupData.qr_svg)}`}
                          alt="TOTP QR Code"
                          className="w-32 h-32 block"
                        />
                      </div>
                      <div className="flex-1 min-w-0 space-y-2 text-center sm:text-left">
                        <p className="text-[11px] font-bold uppercase tracking-wider text-[#475569]">
                          Manual entry key
                        </p>
                        <code className="block text-xs font-mono text-[#0F172A] bg-[#FFFFFF] border border-[#E2E8F0] rounded-[6px] px-2.5 py-2 select-all break-all">
                          {setupData.secret}
                        </code>
                        <button
                          type="button"
                          onClick={() => void handleCopySecret()}
                          className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#0F172A] bg-[#FFFFFF] hover:bg-[#F1F5F9] border border-[#E2E8F0] rounded-[6px] px-2.5 py-1.5 cursor-pointer transition-colors"
                        >
                          {copiedSecret ? (
                            <>
                              <Check className="w-3.5 h-3.5 text-[#15803D]" aria-hidden="true" />
                              <span>Copied key</span>
                            </>
                          ) : (
                            <>
                              <Copy className="w-3.5 h-3.5 text-[#475569]" aria-hidden="true" />
                              <span>Copy key</span>
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  )}

                  <div className="flex flex-col gap-1.5">
                    <label htmlFor="login-totp-code" className="text-xs font-semibold text-[#0F172A]">
                      Authenticator Code
                    </label>
                    <div className="relative flex items-center">
                      {phase === "totp_setup" ? (
                        <ShieldCheck className="w-4 h-4 text-[#64748B] absolute left-3.5 pointer-events-none" aria-hidden="true" />
                      ) : (
                        <KeyRound className="w-4 h-4 text-[#64748B] absolute left-3.5 pointer-events-none" aria-hidden="true" />
                      )}
                      <input
                        id="login-totp-code"
                        name="totp_code"
                        type="text"
                        inputMode="numeric"
                        pattern="\d{6}"
                        maxLength={6}
                        required
                        autoFocus
                        autoComplete="one-time-code"
                        placeholder="000000"
                        value={totpCode}
                        onChange={(e) => setTotpCode(e.target.value.replace(/\D/g, "").slice(0, 6))}
                        className="w-full h-12 pl-10 pr-4 rounded-[8px] border border-[#E2E8F0] bg-[#FFFFFF] text-base tracking-[0.35em] font-mono font-semibold text-[#0F172A] placeholder:text-[#94A3B8] hover:border-[#CBD5E1] focus:outline-none focus:border-[#0F172A] focus:ring-2 focus:ring-[#0F172A]/10 transition-all"
                      />
                    </div>
                  </div>

                  <button
                    type="submit"
                    disabled={submitting || totpCode.length !== 6}
                    className="mt-1 w-full h-11 inline-flex items-center justify-center gap-2 px-4 rounded-[8px] bg-[#0F172A] hover:bg-[#1E293B] text-[#FFFFFF] text-sm font-semibold shadow-xs cursor-pointer active:scale-[0.99] disabled:opacity-50 disabled:cursor-not-allowed transition-all"
                  >
                    <span>
                      {submitting
                        ? "Verifying..."
                        : phase === "totp_setup"
                          ? "Enable 2FA & Sign in"
                          : "Verify & Sign in"}
                    </span>
                    <ArrowRight className="w-4 h-4" aria-hidden="true" />
                  </button>

                  <button
                    type="button"
                    onClick={resetToCredentials}
                    className="inline-flex items-center justify-center gap-1.5 text-xs font-semibold text-[#475569] hover:text-[#0F172A] py-1 cursor-pointer transition-colors"
                  >
                    <ArrowLeft className="w-3.5 h-3.5" aria-hidden="true" />
                    Back to sign in
                  </button>
                </form>
              )}
            </motion.div>
          </AnimatePresence>
        </section>
      </motion.div>
    </main>
  );
}
