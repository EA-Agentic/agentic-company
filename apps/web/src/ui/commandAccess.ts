import type { Capabilities } from '../accessState';

type Permission = 'edit' | 'review' | 'manage';

export function commandPermission(id: string): Permission | null {
    if (id.startsWith('action:')) return 'edit';
    if (id === 'page:settings') return 'manage';
    if (id === 'page:reviews') return 'review';
    return null;
}

export function commandAvailable(id: string, access: Capabilities | null, archived: boolean): boolean {
    const permission = commandPermission(id);
    return !!access && (!permission || access[permission]) && !(archived && permission === 'edit');
}
