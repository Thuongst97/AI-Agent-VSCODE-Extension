import * as vscode from 'vscode';

type Target = 'helper' | 'lean';

interface ModelItem extends vscode.QuickPickItem {
  vendor?: string;
  family?: string;
  auto?: boolean;
}

const TARGETS: Record<Target, { section: string; vendorKey: string; familyKey: string; title: string; autoLabel: string; autoDetail: string }> = {
  helper: {
    section: 'tokenGuard.helper',
    vendorKey: 'copilotVendor',
    familyKey: 'copilotFamily',
    title: 'Token Guard: Select Helper Model (used when the company model is unavailable)',
    autoLabel: '$(sparkle) Auto — cheapest-looking Copilot model',
    autoDetail: 'Cheapest by GitHub price table: GPT-6 Luna / Claude Haiku 5.5 ($0.10 in · $0.50 out per 1M), then other Luna/nano/flash models',
  },
  lean: {
    section: 'tokenGuard.model',
    vendorKey: 'vendor',
    familyKey: 'family',
    title: 'Token Guard: Select Model for @lean',
    autoLabel: '$(comment-discussion) Use the model selected in the chat view',
    autoDetail: '@lean follows the model picker of the chat input',
  },
};

/** Quick pick of the language models that are actually available, written back to settings. */
export async function selectModel(target: Target): Promise<void> {
  const t = TARGETS[target];
  const conf = vscode.workspace.getConfiguration(t.section);
  const curVendor = (conf.get<string>(t.vendorKey) ?? '').trim() || (target === 'helper' ? 'copilot' : '');
  const curFamily = (conf.get<string>(t.familyKey) ?? '').trim();

  const models = await vscode.lm.selectChatModels();
  const byVendor = new Map<string, vscode.LanguageModelChat[]>();
  for (const m of models) {
    byVendor.set(m.vendor, [...(byVendor.get(m.vendor) ?? []), m]);
  }

  const items: ModelItem[] = [
    { label: t.autoLabel, detail: t.autoDetail, auto: true, picked: !curFamily, description: !curFamily ? 'current' : undefined },
  ];
  const vendors = [...byVendor.keys()].sort((a, b) => (a === 'copilot' ? -1 : b === 'copilot' ? 1 : a.localeCompare(b)));
  for (const v of vendors) {
    items.push({ label: v === 'copilot' ? 'GitHub Copilot' : v, kind: vscode.QuickPickItemKind.Separator });
    const seen = new Set<string>();
    for (const m of byVendor.get(v)!.sort((a, b) => a.name.localeCompare(b.name))) {
      if (seen.has(m.family)) {
        continue; // settings store vendor + family, so one entry per family
      }
      seen.add(m.family);
      const isCurrent = !!curFamily && m.family === curFamily && m.vendor === curVendor;
      items.push({
        label: `${isCurrent ? '$(check) ' : ''}${m.name}`,
        description: m.family,
        detail: `${v} · ${m.maxInputTokens.toLocaleString('en-US')} input tokens`,
        vendor: m.vendor,
        family: m.family,
      });
    }
  }
  if (!models.length) {
    items.push({ label: 'No language models available', kind: vscode.QuickPickItemKind.Separator });
  }

  const pick = await vscode.window.showQuickPick(items, {
    title: t.title,
    placeHolder: models.length ? 'Choose a model' : 'No models found — sign in to GitHub Copilot or add a model provider',
    matchOnDescription: true,
    matchOnDetail: true,
  });
  if (!pick) {
    return;
  }
  const scope = vscode.ConfigurationTarget.Global;
  if (pick.auto) {
    await conf.update(t.familyKey, '', scope);
    await conf.update(t.vendorKey, target === 'helper' ? 'copilot' : '', scope);
    vscode.window.showInformationMessage(`Token Guard: ${target === 'helper' ? 'helper' : '@lean'} model set to automatic.`);
    return;
  }
  await conf.update(t.vendorKey, pick.vendor, scope);
  await conf.update(t.familyKey, pick.family, scope);
  vscode.window.showInformationMessage(
    `Token Guard: ${target === 'helper' ? 'helper' : '@lean'} model set to ${pick.label.replace('$(check) ', '')} (${pick.vendor}/${pick.family}).`,
  );
}
