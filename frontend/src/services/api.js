export async function getPublicKey() {
  const response = await fetch('/api/v1/keys/public')
  if (!response.ok) {
    throw new Error('Failed to fetch public key')
  }
  return response.json()
}

export async function postSecurePayload(body) {
  const response = await fetch('/api/v1/sandbox/secure-payload', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  })

  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    throw new Error(data.error || 'Request failed')
  }
  return data
}
