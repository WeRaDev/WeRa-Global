using System.Collections.Generic;
using Tools.UI.Card;
using UnityEngine;

namespace CountryCards.Client
{
    /// <summary>
    /// Extends UiCard's UiCardPile into a 7-slot horizontal Hearthstone-2014 battlefield row
    /// for played Minion cards instead of sending them immediately to UiCardGraveyard.
    /// </summary>
    public class CountryBoardZone : UiCardPile
    {
        public const int MaxBoardMinions = 7;

        [SerializeField] float slotSpacing = 2.1f;
        [SerializeField] float moveSpeed = 8f;
        [SerializeField] Transform boardPivot;

        public bool HasRoom => Cards.Count < MaxBoardMinions;

        public override void AddCard(IUiCard card)
        {
            if (!HasRoom)
                return;

            Cards.Add(card);
            card.transform.SetParent(boardPivot != null ? boardPivot : transform);
            card.RotateTo(Vector3.zero, 40f);
            card.ScaleTo(Vector3.one * 0.85f, 8f);
            Relayout();
            NotifyPileChange();
        }

        public void Relayout()
        {
            var anchor = boardPivot != null ? boardPivot.position : transform.position;
            var totalWidth = (Cards.Count - 1) * slotSpacing;
            var startX = anchor.x - totalWidth * 0.5f;

            for (var i = 0; i < Cards.Count; i++)
            {
                var target = new Vector3(startX + i * slotSpacing, anchor.y, anchor.z);
                Cards[i].MoveTo(target, moveSpeed);
            }
        }
    }
}
