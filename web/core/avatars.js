// Characters students can pick (OpenMoji codes). Same list as server/src/core/avatars.js.
import { THEME } from './scene.js';
import { h } from './dom.js';
export const AVATARS = {
  sky: ['1F436', '1F431', '1F430', '1F43C', '1F438', '1F996', '1F98A', '1F42F', '1F428', '1F435', '1F427', '1F984', '1F989', '1F422', '1F419', '1F439'],
  magic: ['1F98C', '1F427', '26C4', '1F9DD', '1F385', '1F936', '1F43B-200D-2744-FE0F', '1F47C', '1F989', '1F98A', '1F430', '1F9AD', '1F43C', '1F431', '1F9D1-200D-1F384', '1F99D'],
}[THEME];
export const avatarImg = (code, size = 32) => h('img', { class: 'avatar', src: `vendor/openmoji/${code || '1F427'}.svg`, alt: '', width: size, height: size });
