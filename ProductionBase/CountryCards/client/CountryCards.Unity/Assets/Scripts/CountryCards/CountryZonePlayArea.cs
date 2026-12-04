using Tools.UI.Card;
using UnityEngine;
using UnityEngine.EventSystems;

namespace CountryCards.Client
{
    /// <summary>
    /// CountryCards replacement for UiZoneBattleField: validates mana + board limit on drop,
    /// then delegates play resolution to CountryMatchController.
    /// </summary>
    public class CountryZonePlayArea : UiBaseDropZone
    {
        [SerializeField] CountryMatchController matchController;

        protected override void OnPointerUp(PointerEventData eventData)
        {
            if (CardHand == null || matchController == null)
                return;

            var hand = CardHand as UiPlayerHand;
            var selected = hand != null ? hand.SelectedCard : null;
            if (selected == null)
                return;

            if (!matchController.TryPlayFromHand(selected))
                CardHand.Unselect();
        }
    }
}
