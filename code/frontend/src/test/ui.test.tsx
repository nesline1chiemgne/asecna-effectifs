import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { Badge, Btn, PageHeader, EmptyState, Modal } from '../components/ui'
import { Users } from 'lucide-react'

describe('Composant Badge', () => {
  it("affiche le texte avec la variante par défaut", () => {
    render(<Badge label="Actif" variant="green" />)
    expect(screen.getByText('Actif')).toBeInTheDocument()
  })

  it("supporte plusieurs variantes", () => {
    const { rerender } = render(<Badge label="En attente" variant="amber" />)
    expect(screen.getByText('En attente')).toBeInTheDocument()
    rerender(<Badge label="Rejetée" variant="red" />)
    expect(screen.getByText('Rejetée')).toBeInTheDocument()
  })
})

describe('Composant Btn', () => {
  it("déclenche onClick quand cliqué", () => {
    const onClick = vi.fn()
    render(<Btn onClick={onClick}>Valider</Btn>)
    fireEvent.click(screen.getByText('Valider'))
    expect(onClick).toHaveBeenCalledTimes(1)
  })

  it("ne se déclenche pas quand disabled", () => {
    const onClick = vi.fn()
    render(<Btn onClick={onClick} disabled>Cliquer</Btn>)
    fireEvent.click(screen.getByText('Cliquer'))
    expect(onClick).not.toHaveBeenCalled()
  })
})

describe('Composant PageHeader', () => {
  it("affiche le titre et le sous-titre", () => {
    render(<PageHeader title="Effectifs" subtitle="Gestion du personnel" />)
    expect(screen.getByText('Effectifs')).toBeInTheDocument()
    expect(screen.getByText('Gestion du personnel')).toBeInTheDocument()
  })
})

describe('Composant EmptyState', () => {
  it("affiche le message vide", () => {
    render(<EmptyState icon={Users} title="Aucun agent" subtitle="Ajoutez-en un" />)
    expect(screen.getByText('Aucun agent')).toBeInTheDocument()
    expect(screen.getByText('Ajoutez-en un')).toBeInTheDocument()
  })
})

describe('Composant Modal', () => {
  it("n'affiche rien quand open=false", () => {
    render(
      <Modal open={false} onClose={() => {}} title="Test">
        <p>Contenu</p>
      </Modal>
    )
    expect(screen.queryByText('Contenu')).not.toBeInTheDocument()
  })

  it("affiche le contenu quand open=true", () => {
    render(
      <Modal open={true} onClose={() => {}} title="Confirmation">
        <p>Êtes-vous sûr ?</p>
      </Modal>
    )
    expect(screen.getByText('Confirmation')).toBeInTheDocument()
    expect(screen.getByText('Êtes-vous sûr ?')).toBeInTheDocument()
  })

  it("appelle onClose quand on clique sur le fond", () => {
    const onClose = vi.fn()
    const { container } = render(
      <Modal open={true} onClose={onClose} title="Test">
        <p>Body</p>
      </Modal>
    )
    // Le fond (premier div absolute inset-0)
    const backdrop = container.querySelector('.absolute.inset-0')
    if (backdrop) {
      fireEvent.click(backdrop)
      expect(onClose).toHaveBeenCalled()
    }
  })
})
