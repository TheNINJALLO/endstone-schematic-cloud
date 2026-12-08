// Runs only in a disposable vanilla BDS world; emits one JSON record per line.
import * as mc from '@minecraft/server';

const emit = (category, entry) => console.warn('NINJOS_CATALOG:' + JSON.stringify({category, entry}));

function* collect() {
    const errors = [];
    for (const [category, typeName] of [
        ['blocks', 'BlockTypes'], ['items', 'ItemTypes'], ['entities', 'EntityTypes'],
        ['effects', 'EffectTypes'], ['enchantments', 'EnchantmentTypes'],
        ['biomes', 'BiomeTypes'], ['block_states', 'BlockStates'],
    ]) {
        try {
            const values = mc[typeName].getAll();
            for (const value of values) {
                const entry = {identifier: value.id};
                if (category === 'blocks') {
                    const permutation = mc.BlockPermutation.resolve(value.id);
                    entry.default_states = permutation.getAllStates();
                    entry.tags = permutation.getTags();
                    entry.item_identifier = permutation.getItemStack()?.typeId ?? null;
                } else if (category === 'block_states') {
                    entry.identifier = value.id;
                    entry.values = value.validValues;
                } else if (category === 'items') {
                    const stack = new mc.ItemStack(value.id);
                    entry.tags = stack.getTags();
                    entry.components = stack.getComponents().map(c => c.typeId);
                    entry.max_stack_size = stack.maxAmount;
                } else if (category === 'enchantments') {
                    entry.max_level = value.maxLevel;
                }
                emit(category, entry);
                yield;
            }
        } catch (error) { errors.push({category, error: String(error)}); }
    }
    try {
        const effects = mc.Potions.getAllEffectTypes();
        const delivery = mc.Potions.getAllDeliveryTypes();
        for (const value of effects) {
            emit('potion_effects', {identifier: value.id, duration_ticks: value.durationTicks});
        }
        for (const value of delivery) emit('potion_delivery_types', {identifier: value.id});
        for (const effect of effects) for (const type of delivery) {
            try {
                const stack = mc.Potions.resolve(effect, type);
                emit('potions', {effect: effect.id, delivery: type.id, item_identifier: stack.typeId});
            } catch (error) {
                emit('unavailable_potion_combinations', {effect: effect.id, delivery: type.id, error: String(error)});
            }
            yield;
        }
    } catch (error) { errors.push({category: 'potions', error: String(error)}); }
    emit('completion', {errors});
}

mc.system.runTimeout(() => mc.system.runJob(collect()), 20);
