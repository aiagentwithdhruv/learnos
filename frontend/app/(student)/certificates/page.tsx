"use client";

import { useEffect, useState } from "react";
import { Award, Download, ExternalLink } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { apiGet } from "@/lib/api";
import { formatDate } from "@/lib/utils";

interface Certificate { id: string; title: string; verification_code: string; status: string; issued_at: string; pdf_url?: string; }

export default function CertificatesPage() {
  const [certs, setCerts] = useState<Certificate[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiGet<{ data: Certificate[] }>("/certificates")
      .then((res) => setCerts(res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="animate-pulse h-48 bg-gray-200 rounded-card" />;

  return (
    <div className="space-y-6">
      <h1 className="page-title">My Certificates</h1>
      {certs.length === 0 ? (
        <Card className="text-center py-12">
          <Award className="w-12 h-12 mx-auto mb-3 text-brand/30" />
          <p className="text-text-muted">Complete courses to earn certificates.</p>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {certs.map((cert) => (
            <Card key={cert.id}>
              <div className="flex items-start gap-4">
                <div className="w-12 h-12 bg-brand/10 rounded-lg flex items-center justify-center flex-shrink-0">
                  <Award className="w-6 h-6 text-brand" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-text-primary">{cert.title}</h3>
                  <p className="text-xs text-text-muted mt-1">Issued {formatDate(cert.issued_at)}</p>
                  <div className="flex gap-2 mt-2">
                    <Badge variant="success">{cert.status}</Badge>
                    <Badge>{cert.verification_code}</Badge>
                  </div>
                  <div className="flex gap-3 mt-3">
                    {cert.pdf_url && (
                      <a href={cert.pdf_url} className="text-xs text-brand flex items-center gap-1"><Download className="w-3 h-3" />Download</a>
                    )}
                    <a href={`/certificates/verify/${cert.verification_code}`} className="text-xs text-brand flex items-center gap-1"><ExternalLink className="w-3 h-3" />Verify</a>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
