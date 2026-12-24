import type { Building } from '../../board/types'
import { plan, type MapId } from '../../board/maps'
import type { SheetName } from './surfaces'

/** Tout ce qui change d’une carte à l’autre dans l’image, hors formes du décor. */
type Theme = {
  sheet: SheetName
  /** Rues goudronnées, trottoirs et marquages ; sinon pistes et sable. */
  paved: boolean
  /** Couleur du vide autour du plateau, vers laquelle les abords se fondent. */
  surround: number
  /** Une teinte par usage : le joueur reconnaît le bâtiment à sa façade. */
  facades: Record<Building['kind'], number[]>
  cap: number
  footing: number
  shutter: { main: number; light: number; pale: number }
  climbers: number[]
  awnings: Record<'cafe' | 'shop', [number, number]>
  signs: Record<string, [string, number]>
  light: { sun: number; power: number; sky: number; ground: number; fill: number; horizon: [string, string]; zenith: string; reflection: number }
}

const themes: Record<MapId, Theme> = {
  arcades: {
    sheet: 'arcades', paved: true, surround: 0x111b20,
    facades: { residence: [0xa58370, 0xa08a74, 0x977a6c], cafe: [0x6f918c, 0x66888a], shop: [0xa8664c, 0x9c6650], workshop: [0x838c80, 0x79857f] },
    cap: 0x9f917b, footing: 0x6d675d,
    shutter: { main: 0x3f6f70, light: 0x4a7c7c, pale: 0x4f8081 },
    climbers: [0x3b4a30, 0x4b5b37, 0x5d6c42, 0x71794c, 0x878560],
    awnings: { cafe: [0x3f6f70, 0x8b8a7c], shop: [0x7a4238, 0x8b8a7c] },
    signs: {
      'Café du Square': ['CAFÉ DU SQUARE', 0xffb45e], 'Atelier municipal': ['ATELIER', 0x8fd6d2], 'Épicerie des Forges': ['ÉPICERIE', 0xff9d6b],
      'Garage des Verriers': ['GARAGE', 0x8fd6d2], 'Café du Jardin': ['CAFÉ', 0xffb45e], 'Supérette du Levant': ['SUPÉRETTE', 0x9fe0c4],
      'Dépôt des Quais': ['DÉPÔT', 0x8fd6d2], 'Buvette de la Promenade': ['BUVETTE', 0xffb45e], 'Halle du Marché': ['HALLE', 0xff9d6b],
      'Atelier des Écluses': ['ÉCLUSES', 0x8fd6d2], 'Comptoir des Pêcheurs': ['COMPTOIR', 0x9fe0c4], 'Hangar de la Digue': ['HANGAR', 0x8fd6d2],
    },
    light: { sun: 0xffba74, power: 4.5, sky: 0x8fbcd0, ground: 0x4c4240, fill: 1.6, horizon: ['.16, .3, .38', '2.2, .95, .36'], zenith: '.13, .22, .31', reflection: .95 },
  },
  sables: {
    sheet: 'sables', paved: false, surround: 0x2b231d,
    facades: { residence: [0xc7a27c, 0xbf9872, 0xccab86], cafe: [0xb3a88f, 0xbcad90], shop: [0xb98562, 0xb07b5a], workshop: [0xa89679, 0x9f8d72] },
    cap: 0xb59c7c, footing: 0x8c745a,
    shutter: { main: 0x2b6f86, light: 0x357f95, pale: 0x3f8ba0 },
    climbers: [0x4b5b37, 0x7a2a52, 0x9c3767, 0xb84c7d, 0x5d6c42],
    awnings: { cafe: [0x2b6f86, 0xc9b48c], shop: [0xa5432c, 0xd0b078] },
    signs: {
      'Caravansérail': ['CARAVANSÉRAIL', 0xffb45e], 'Forge du Nord': ['FORGE', 0xff9d6b], 'Échoppe des Tapis': ['TAPIS', 0xff9d6b],
      'Atelier du Cuivre': ['CUIVRE', 0xffc27a], 'Café des Dattes': ['CAFÉ', 0xffb45e], 'Herboristerie': ['HERBORISTE', 0x9fe0c4],
      'Boulangerie du Souk': ['BOULANGERIE', 0xffb45e], 'Station de pompage': ['POMPE', 0x8fd6d2], 'Thé du Rempart': ['THÉ', 0x9fe0c4],
      'Caserne': ['CASERNE', 0xff9d6b], 'Entrepôt des Sels': ['ENTREPÔT', 0x8fd6d2], 'Relais du Désert': ['RELAIS', 0xffb45e],
      'Campement des Fouilles': ['FOUILLES', 0x9fe0c4], 'Hangar du Convoi': ['HANGAR', 0x8fd6d2],
    },
    light: { sun: 0xffdcb4, power: 4.1, sky: 0xaecbe0, ground: 0x7d6a56, fill: 1.3, horizon: ['.42, .4, .38', '2.5, 1.3, .55'], zenith: '.2, .3, .42', reflection: .85 },
  },
}

export const theme = () => themes[plan.id as MapId]
